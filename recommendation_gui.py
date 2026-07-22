import tkinter as tk
from tkinter import *
import pandas as pd
import difflib

from PIL import Image, ImageTk #lets TK display images

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

#colors
BACKGROUND = "#1B1F2A"
CARD = "#2A3042"
GREEN = "#00C853"
BLUE = "#42A5F5"
RED = "#F44336"
TEXT = "white"
LIGHT = "#B0BEC5"

#LOAD DATA
#read the movie dataset
movies = pd.read_csv("movies.csv")      #READ DATASET

#creates a new column with all movi titles in lower case
movies["title_lower"] = movies["title"].str.lower()

##converts genres text into numerical vectors so that computer can understand
vectorizer = TfidfVectorizer()                  
tfidf_matrix = vectorizer.fit_transform(movies["genre"])             #TF-IDF

#it remembers which movie represent which numbers 
#it also compares every movie with every other movie(calculates similarities between all movies)
#if a movie is 100% similar to some other movie it will show 1.0 value other less than that
similarity = cosine_similarity(tfidf_matrix)          #COSINE SIMILARITY

#keep poster images alive 
poster_images = []

#dictionary
movie_description = {
    "Avengers":"Earth's mightiest hero unite to stop Loki and save the world from an alien invasion",
    "Iron Man":"Billionare Tony Stark builds a powerful armored suit and becomes the superhero Iron Man",
    "Captain America":"Steve Rogers becomes a super soldier and fights to defend freedom during World War II",
    "Thor":"The god of thunder is banished to Earth and learns humility while protecting humanity",
    "Doctor Strange":"A brilliant surgeon learns the mystic arts to protect Earth from magical threats",
    "Guardians of the Galaxy":"A group of unlikely space heroes work together to save the galaxy",
    "Batman":"Gotham's Dark Knight fights crime using intelligence and gadgets and determination",
    "The Dark Knight":"Batman faces the joker a criminal mastermind who pushes Gotham city into chaos",
    "Titanic":"A young couple from different social classes fall in love aboard the ill-fated RMS Titanic",
    "The Notebook":"A heartfelt lovestory that follows two young lovers through years of separation and reunion",
    "La La Land":"A jazz musician and an aspiring actress pursue their dreams while falling in love in los Angeles",
    "Harry Potter":"A young wizard discovers his magical destiny while studying at Hogwarts school of Witchcraft and Wizardry",
    "Fantastic Beasts":"Magizoologist Newt Scamander embarks on magical adventures while protecting extraordinary creatures",
    "The Hobbit":"Bilbo Baggins joins a group of dwarves on an epic quest to reclaim their homeland from a dragon",
    "The Lord of the Rings":"Frodo Baggins and his companions journey across Middle-earth to destroy the one ring and defeat evil"
}

def clear_cards():
    poster_images.clear()

    for card in movie_cards:

        for widget in card.winfo_children():
            widget.destroy()

def create_movie_card(card, title, genre, score, poster_path, description, release_year, imdb_rating):
    def open_popup(event):
        show_movie_details(title, genre, description, poster_path, score, release_year, imdb_rating)

    try:
        image = Image.open(poster_path)
        image = image.resize((125,185))
        photo = ImageTk.PhotoImage(image)
        poster_images.append(photo)
        poster = tk.Label(card, image = photo, bg = CARD)
        poster.pack(pady =(12,8))
        poster.bind("<Button-1>", open_popup)
    except:
        poster = tk.Label(card, text = "No Image", width = 15, height = 10, bg = "#444", fg = "white")
        poster.pack(pady = (10,5))

    title_label = tk.Label(card, text = title, bg = CARD, fg = "white", font = ("Segoe UI", 10, "bold"), wraplength = 130, justify = "center")
    title_label.pack()
    title_label.bind("<Button-1>", open_popup)

    genre_label = tk.Label(card, text = genre, bg = CARD, fg = "#D0D7E2", font = ("Segoe UI", 9), wraplength = 130, justify = "center")
    genre_label.pack()
    genre_label.bind("<Button-1>", open_popup)

    score_label = tk.Label(card, text = f"⭐{score:.1f}% Match", bg = "#00C853", fg = "white", font = ("Segoe UI", 9, "bold"), padx = 8, pady = 3)
    score_label.pack(pady = 8)
    score_label.bind("<Button-1>", open_popup)

def show_movie_details(title, genre, description, poster_path, score, release_year, imdb_rating):

    popup = tk.Toplevel(root)
    popup.title(title)
    popup.geometry("450x700")
    popup.configure(bg=BACKGROUND)
    popup.resizable(False, False)

    # Poster
    try:
        image = Image.open(poster_path)
        image = image.resize((220, 320))
        photo = ImageTk.PhotoImage(image)

        poster_label = tk.Label( popup, image=photo, bg=BACKGROUND)
        poster_label.image = photo
        poster_label.pack(pady=15)

    except:
        tk.Label(popup, text="No Poster Available", bg=BACKGROUND, fg="white", font=("Segoe UI", 12)).pack(pady=15)

    # Movie Title
    tk.Label(popup, text=title, bg=BACKGROUND, fg="white", font=("Segoe UI",18,"bold"), wraplength=380).pack()

    #IMDB Rating
    tk.Label(popup, text = f"⭐ IMDB Rating: {imdb_rating}/10", bg = BACKGROUND, fg = "gold", font = ("Segoe UI", 11, "bold")).pack()

    #release year
    tk.Label(popup, text = f"Release Year: {release_year}", bg = BACKGROUND, fg = "white", font = ("Segoe UI", 11)).pack(pady = (2, 8)) 

    # Genre
    tk.Label(popup, text=genre, bg=BACKGROUND, fg=LIGHT, font=("Segoe UI",11)).pack(pady=5)

    # Match %
    tk.Label(popup, text=f"⭐ {score:.1f}% Match", bg=GREEN, fg="white", font=("Segoe UI",10,"bold"), padx=12, pady=5).pack(pady=10)

    # Description
    tk.Label(popup, text=description, bg=BACKGROUND, fg="white", font=("Segoe UI",11), wraplength=380, justify="left").pack(padx=20,pady=10)

    # Close Button
    tk.Button(popup, text="Close", command=popup.destroy, bg=RED, fg="white", font=("Segoe UI",11,"bold"), width=12).pack(pady=20)


def recommended_movies():
    movie_name = movie_entry.get().strip().lower()  #return a copy of string in lowercase

    print(f"'{movie_name}'")

    if not movie_name:
        print("EMPTY")
        clear_cards()
        result_box.delete(1.0, tk.END)
        result_box.insert(tk.END, "Please enter a movie name!")
        return

    clear_cards()

    result_box.delete(1.0, tk.END)

    if movie_name not in movies["title_lower"].values:
        result_box.insert(tk.END, "Movie not found!\n")  #if movie title not found return this

        #to get close matches to the movie given
        suggestions = difflib.get_close_matches(movie_name, movies["title_lower"].tolist(), n =3, cutoff = 0.5)
        print(suggestions)

        if suggestions:
            result_box.insert(tk.END, "\nDid you mean:\n")

            for suggestion in suggestions:
                original_title = movies.loc[movies["title_lower"] == suggestion, "title"].values[0]
                result_box.insert(tk.END, f"{original_title}\n")
                print(original_title)

        else:
            result_box.insert(tk.END, "\nNo similar movies found.")

        return
            
    movie_index = movies[movies["title_lower"] == movie_name].index[0]

    #enumerate attaches the movie index to every score(similarity) and get us 
    # the similarity score and store them as list
    similarity_scores = list(enumerate(similarity[movie_index]))

    #sort movies based on similarity score(highest first)

    #sort all movie from most similar to least similar
    sorted_movies = sorted(similarity_scores, key = lambda x: x[1], reverse = True)

    #result_box.insert(tk.END, "Recommended Movies\n\n")

    count = 0

    searched_movie = movies.iloc[movie_index]["title"]
    result_box.insert(tk.END, f"Showing top 5 recommendations for '{searched_movie}'") 

    #recommendation loop
    for movie in sorted_movies:
        #skip the movie itself
        if movie[0] == movie_index:  #if we searched for avengers first result will be avengers only
            continue                 #skip it
        
        movie_data = movies.iloc[movie[0]]
        title = movie_data["title"]
        genre = movie_data["genre"]
        score = movie[1] * 100
        poster = movie_data["poster"]
        description = movie_data["description"]
        release_year = movie_data["release_year"]
        imdb_rating = movie_data["imdb_rating"]

        create_movie_card(movie_cards[count], title, genre, score, poster, description, release_year, imdb_rating)
        movie_cards[count].bind("<Button-1>", lambda e, t = title, g = genre, d = description, p = poster, s = score, y = release_year, r = imdb_rating : show_movie_details(t, g, d, p, s, y, r)) 

        count += 1  #keeps track of how many recommendations we've printed

        if  count == 5:  #stop after printing 5 recommendations
            break

#clear button
def clear_all():
    movie_entry.delete(0, tk.END)
    result_box.delete(1.0, tk.END)
    clear_cards()

#create the main window
root = tk.Tk()     #create application window

root.title("Movie Recommendation System")     #sets title

#center the window on screen
window_width = 1100
window_height = 700


screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

x = (screen_width // 2) - (window_width // 2)
y = (screen_height // 2) - (window_height // 2)

root.geometry(f"{window_width}x{window_height}+{x}+{y}")

root.configure(bg = BACKGROUND)   #change background to light gray blue

root.resizable(True, True)

#heading
heading = tk.Label(root, text = "🎬 Movie Recommendation System", font = ("Segoe UI", 24, "bold"), bg = BACKGROUND, fg = TEXT)
heading.pack(pady = 15)

#input label
label = tk.Label(root, text = "Enter Movie Name:", font = ("Segoe UI", 12), bg = BACKGROUND, fg = TEXT)
label.pack()

#textbox
movie_entry = tk.Entry(root, font = ("Segoe UI", 15), width = 35, bd = 4, relief = "groove", justify = "center")
movie_entry.pack(pady = 12)
movie_entry.bind("<Return>", lambda event: recommended_movies()) 

#button frame
button_frame = tk.Frame(root, bg = BACKGROUND)
button_frame.pack(pady = 8)

#HEADING
results_label = tk.Label( root, text = "✨ Recommendations", font = ("segoe UI", 16, "bold"), bg = BACKGROUND, fg = TEXT)
results_label.pack(pady = (12, 6))

#cards button frame
cards_frame = tk.Frame(root, bg = BACKGROUND) 
cards_frame.pack(pady = 5) 

movie_cards = []

for i in range(5):
    card = tk.Frame(cards_frame, bg = "#30384D", width = 170, height = 297, bd = 0, highlightbackground = "#4A5568", highlightthickness = 1)
    card.pack(side = tk.LEFT, padx = 12, pady = 10)
    card.pack_propagate(False)
    movie_cards.append(card)

#recommend button
recommended_button = tk.Button(button_frame, text = "Recommend", font = ("Segoe UI", 12, "bold"), bg =GREEN, fg = TEXT, command = recommended_movies, width = 12, height = 1, cursor = "hand2")
recommended_button.pack(side = tk.LEFT, padx = 10)

#clear button
clear_button = tk.Button(button_frame, text = "Clear", font = ("Segoe UI", 12, "bold"), bg = BLUE, fg = TEXT, command = clear_all, width = 12, height = 1, cursor = "hand2")
clear_button.pack(side = tk.LEFT, padx = 10)

#exit button
exit_button = tk.Button(button_frame, text = "Exit", command = root.destroy, bg = RED, fg = TEXT, font = ("Segoe UI", 12, "bold"), width = 12, height = 1, cursor = "hand2")
exit_button.pack(side = tk.LEFT, pady = 10) 

#shows recommendations
result_box = tk.Text(root, width = 55, height = 10, font = ("Consolas", 12), bd = 2, relief = "solid", bg = CARD, fg = TEXT)
result_box.pack(pady = 8) 
result_box.config(padx = 5, pady = 5)
result_box.insert(tk.END, "Welcome!\n\nType a Movie name and click Recommend.\n\nYou'll receive the top 5 most similar movies")

def on_enter_green(e):
    recommended_button.config(bg = "#00E676")

def on_leave_green(e):
    recommended_button.config(bg = GREEN)

def on_enter_blue(e):
    clear_button.config(bg = "#64B5F6")

def on_leave_blue(e):
    clear_button.config(bg = BLUE)

def on_enter_red(e):
    exit_button.config(bg = "#EF5350")

def on_leave_red(e):
    exit_button.config(bg = "#F44336")

recommended_button.bind("<Enter>", on_enter_green)
recommended_button.bind("<Leave>", on_leave_green)

clear_button.bind("<Enter>", on_enter_blue)
clear_button.bind("<Leave>", on_leave_blue)

exit_button.bind("<Enter>", on_enter_red)
exit_button.bind("<Leave>", on_leave_red)

#starts the window
root.mainloop()#without this the window will close immediately