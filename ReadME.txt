-------------------BACKEND SET UP------------------------------------
1] Install python 
2] check python version --> python --version
3] open cmd terminal
4] make virtual env --> python -m venv venv
5] activate virtual env --> venv\Scripts\activate.bat
6] insatll libraries , make main.py , add code and understand 
7] make .env file and add api there
8] run --> uvicorn main:app --reload
9] go to browser--> http://127.0.0.1:8000/docs to see the swagger doc 
10] test your app

-------------------FRONT END SET UP------------------------------------
1] Open cmd in globally 
2] npm install -g @angular/cli
3] close CMD
4] open new cmd give command --> 'ng version' U can see 'angular CLI'
5] go to python app / desired folder 
6] open terminal and give command 'ng new frontend'
7] Packages will install 
8] Open src/app/app.component.html and delete everything inside it. We will add our own code here later.
9] Open src/app/app.module.ts. We need to tell Angular that our app will be making HTTP requests to the backend. Import HttpClientModule and add it to the imports array.
10] Open app.config.ts change it 
11] run--> npx ng serve




