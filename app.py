#FLask is a class
from website import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True) #sets to true only for developpement