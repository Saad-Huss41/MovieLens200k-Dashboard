import pandas as pd
import streamlit as st
import altair as alt
import plotly.express as px

# --- Page Configuration ---
st.set_page_config(
    page_title="Movie Analysis Dashboard",
    page_icon="🍿",
    layout="wide",
    initial_sidebar_state="expanded")

# Use Streamlit's dark theme for Altair charts
alt.themes.enable("dark")

# --- Data Loading ---
@st.cache_data
def load_data(path):
    """Loads the dataset from the specified path."""
    df = pd.read_csv(path)
    # FIX: Removed .head() to load the entire dataset, not just the first 5 rows.
    return df

# Load data using a relative path that works both locally and when deployed
try:
    data = load_data('movie_ratings.csv') # Assuming the file is in the same directory
except FileNotFoundError:
    st.error("Error: The 'movie_ratings.csv' file was not found. Please make sure it's in the correct folder.")
    st.stop()


# --- Main Dashboard ---
st.title("🍿 Movie Analysis Dashboard")

# --- Section 1: Movie-Specific Analysis ---
st.header("1. Movie Details and Rating Over Time")

# Create a single selectbox for the movie at the top
movie_options = sorted(data['title'].unique())
selected_movie = st.selectbox('Select a Movie to Analyze', options=movie_options)

# Create two columns for a cleaner layout
col1, col2 = st.columns(2)

with col1:
    st.subheader(f"Genres for '{selected_movie}'")
    # Filter the DataFrame to get data only for the selected movie
    movie_genre_data = data[data['title'] == selected_movie]

    # FIX: A pie chart isn't ideal for a single movie's genres.
    # Instead, we'll just display them cleanly.
    if not movie_genre_data.empty:
        # --- FIX STARTS HERE ---
        # 1. Get all genre strings for the movie, split them by '|', and explode into a single series.
        all_genres = movie_genre_data['genres'].str.split('|').explode()
        # 2. Get the unique genres from that series.
        unique_genres = all_genres.unique()
        # 3. Display each unique genre.
        for genre in unique_genres:
            if genre: # Ensure we don't display empty strings if they exist
                st.info(genre)
        # --- FIX ENDS HERE ---
    else:
        st.write("No genre data available.")


with col2:
    st.subheader(f"Average Rating for '{selected_movie}' Over Time")
    # FIX: Re-using the 'selected_movie' variable from the selectbox above. No need for a second one.
    movie_data = data[data['title'] == selected_movie]
    if not movie_data.empty and 'year' in movie_data.columns:
        ratings_by_year = movie_data.groupby('year')['rating'].mean().reset_index()
        ratings_by_year = ratings_by_year.sort_values('year')

        fig_line = px.line(
            ratings_by_year,
            # FIX: The column is named 'year', not 'rating_year'.
            x='year',
            y='rating',
            title=f'Average Rating Trend',
            markers=True,
            labels={'year': 'Year of Rating', 'rating': 'Average Rating'}
        )
        fig_line.update_layout(xaxis_title='Year', yaxis_title='Average Rating')
        st.plotly_chart(fig_line, use_container_width=True)
    else:
        st.write("No rating data available for this movie.")


# --- Section 2: Genre-Wide Analysis ---
st.header("2. Average Ratings by Genre")
# Split genres into separate rows for accurate grouping
genre_data = data.assign(genres=data['genres'].str.split('|')).explode('genres')
genre_ratings_avg = genre_data.groupby('genres')['rating'].mean().reset_index()
genre_ratings_avg = genre_ratings_avg.sort_values(by='rating', ascending=False)

fig2 = px.bar(
    genre_ratings_avg,
    x='genres',
    y='rating',
    title='Average Movie Ratings by Genre',
    labels={'genres': 'Genre', 'rating': 'Average Rating'},
    color='rating',
    color_continuous_scale='Viridis'
)
# FIX: Displaying the correct figure variable 'fig2' instead of 'fig'.
st.plotly_chart(fig2, use_container_width=True)


# --- Section 3: Highest Rated Movies ---
st.header("3. Highest Rated Movies (with a minimum number of ratings)")
min_ratings_threshold = st.radio(
    "Select a minimum rating threshold:",
    options=(50, 150),
    format_func=lambda x: f"{x}+ ratings",
    horizontal=True
)

# Filter for movies that meet the rating count threshold
popular_movies_df = data.groupby('title').filter(lambda x: len(x) >= min_ratings_threshold)

if not popular_movies_df.empty:
    # Calculate average rating and count, then sort
    average_ratings = popular_movies_df.groupby('title')['rating'].agg(['mean', 'count'])
    highest_rated = average_ratings.sort_values(by='mean', ascending=False)
    highest_rated = highest_rated.rename(columns={'mean': 'Average Rating', 'count': 'Number of Ratings'})

    st.dataframe(
        highest_rated.head(15),
        use_container_width=True,
        column_config={
            "Average Rating": st.column_config.ProgressColumn(
                "Average Rating",
                format="%.2f ★",
                min_value=0,
                max_value=5,
            ),
        }
    )
else:
    st.warning(f"No movies found with at least {min_ratings_threshold} ratings.")
