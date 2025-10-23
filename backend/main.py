from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
import pandas as pd
from typing import List
import json

# --- New Imports for Groq and .env ---
from groq import Groq
from dotenv import load_dotenv

# --- Load environment variables from .env file ---
load_dotenv()

app = FastAPI()

# CORS Middleware (no changes here)
origins = ["http://localhost:4200"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Initialize the Groq Client ---
try:
    groq_api_key = os.environ.get("GROQ_API_KEY")
    print(f"-----> [DEBUG] Loaded Groq API Key: {groq_api_key} <-----")
    if not groq_api_key:
        raise ValueError("GROQ_API_KEY not found in .env file")
    client = Groq(api_key=groq_api_key)
except Exception as e:
    print(f"Error initializing Groq client: {e}")
    client = None

def analyze_relationships_with_groq(file_paths: List[str]):
    """
    This is our new RAG function. It retrieves column names,
    augments a prompt, and generates an analysis using Groq.
    """
    if not client:
        raise HTTPException(status_code=500, detail="Groq client not initialized. Check API key.")

    # 1. RETRIEVAL: Get column names from each CSV
    column_details = ""
    file_names = []
    for path in file_paths:
        file_name = os.path.basename(path)
        file_names.append(file_name)
        try:
            df = pd.read_csv(path, nrows=0) # Read only headers for speed
            column_details += f"File '{file_name}' has columns: {list(df.columns)}\n"
        except Exception as e:
            return {"error": f"Could not read columns from {file_name}: {e}"}

    # 2. AUGMENTATION: Create a powerful prompt for the LLM
    prompt = f"""
    You are an expert data analyst. Your task is to find potential relationships between columns in the following CSV files.

    Here is the information about the files and their columns:
    ---
    {column_details}
    ---

    Analyze the column names and identify columns that likely refer to the same data, even if the names are slightly different (e.g., 'group_id', 'grp_id', 'groupid').

    Provide your response in a strict JSON format. The JSON object should have two keys:
    1. "summary": A brief, one-sentence summary of your findings.
    2. "potential_relationships": A list of objects, where each object represents a potential relationship and has the following keys:
        - "column_name": The common name you've identified for the related columns (e.g., "Group ID").
        - "files": A list of the file names that contain this column.
        - "reasoning": A short explanation for why you think they are related.

    Example response format:
    {{
      "summary": "Found potential links for user and group identifiers across multiple files.",
      "potential_relationships": [
        {{
          "column_name": "Group ID",
          "files": ["file1.csv", "file2.csv"],
          "reasoning": "Columns 'group_id' and 'grp_id' are common variations for a group identifier."
        }}
      ]
    }}

    Now, analyze the provided file information and generate the JSON response.
    """

    # 3. GENERATION: Call the Groq API
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model="llama3-8b-8192", 
            temperature=0.2,
            response_format={"type": "json_object"}, 
        )
        response_content = chat_completion.choices[0].message.content
        # Parse the JSON string from the model into a Python dictionary
        return json.loads(response_content)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error communicating with Groq API: {e}")


# --- Updated File Upload Endpoint ---
@app.post("/upload-csv/")
async def upload_csv(files: List[UploadFile] = File(...)):
    UPLOAD_DIRECTORY = "./uploaded_csvs"
    if not os.path.exists(UPLOAD_DIRECTORY):
        os.makedirs(UPLOAD_DIRECTORY)

    file_paths = []
    filenames = []
    for file in files:
        file_path = os.path.join(UPLOAD_DIRECTORY, file.filename)
        with open(file_path, "wb") as buffer:
            buffer.write(await file.read())
        file_paths.append(file_path)
        filenames.append(file.filename)

    # --- Call the new Gen AI function ---
    analysis = analyze_relationships_with_groq(file_paths)

    return {"filenames": filenames, "analysis": analysis}