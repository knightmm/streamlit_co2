import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
from streamlit_extras.let_it_rain import rain

def example() -> None:
    rain(
        emoji="🌍",
        font_size=54,
        falling_speed=7,
        animation_length="5",
    )
    
example()
   
st.title("Explore Global CO₂ Emissions")

df = pd.read_csv("data/co2.csv", sep=";")
df = df.rename(columns={"Country Name": "country_name", "Country Code": "country_code", "Year": "year", "CO2 Per Capita (metric tons)": "co2"})
df = df.dropna(subset=["co2"])

geo_data = pd.read_csv("data/geo_data.csv", sep=",")
geo_data.columns = geo_data.columns.str.lower()
geo_filter = geo_data[["three_letter_country_code", "continent_name"]].rename(columns={"three_letter_country_code": "country_code"}).drop_duplicates(subset="country_code")
merged = pd.merge(df, geo_filter, on="country_code", how="left")

start = df.year.min()
end = df.year.max()

start_year, end_year = st.slider("What period would you like to look at?", start, end, value=(start,end))
nb_displayed = st.selectbox("How many countries to display?", [3,5,10,20,30], width=250)

def top_n_emitters_v2(merged, start_year=2008, end_year=2011, nb_displayed=10):
    year_filter = merged[merged["year"].between(start_year, end_year, inclusive="both")]
    data = year_filter.groupby(["country_name", "continent_name"])["co2"].mean().sort_values(ascending=False).head(nb_displayed).reset_index()
    fig = px.bar(data, x="country_name", y="co2", color="continent_name", category_orders={"country_name": data["country_name"].tolist()}, labels={"country_name": "Country", "co2": "Average CO₂ per Capita", "continent_name": "Continent"})
    return fig 

st.subheader(f"Top {nb_displayed} CO₂ Emitters Between {start_year} and {end_year}")
top_emitters = top_n_emitters_v2(merged, start_year, end_year, nb_displayed)
st.plotly_chart(top_emitters)

st.subheader("Where in the World?")
map = px.scatter_geo(merged.sort_values("year"), locations="country_code", size="co2", color="continent_name", hover_name="country_name", projection="equirectangular", animation_frame="year", labels={"continent_name": "Continent", "co2": "CO₂ per Capita", "country_name": "Country"}, hover_data={"country_code": False, "continent_name": True, "co2": ":.2f", "year": False})

map.update_geos(
    showcoastlines=True,
    coastlinecolor="Gray",
    showland=True,
    landcolor="rgb(240,240,240)",
    showocean=True,
    oceancolor="rgb(230,245,255)",
    showcountries=True,
    countrycolor="LightGray"
)

st.plotly_chart(map)

