import streamlit as st
import pandas as pd
import altair as alt
url = "https://nyc3.digitaloceanspaces.com/owid-public/data/energy/owid-energy-data.csv"
df = pd.read_csv(url)


#chart 1
st.header("Where does America's electricity come from?")
countries = sorted(df["country"].unique())
country = st.selectbox("Pick a country", countries, index=countries.index("United States"))

sources = {
    "coal_share_elec": "Coal",
    "oil_share_elec": "Oil",
    "hydro_share_elec": "Hydro",
    "wind_share_elec": "Wind",
    "gas_share_elec": "Natural gas",
    "solar_share_elec": "Solar",
    "nuclear_share_elec": "Nuclear",
}
esource = df[df["country"] == country][["year"] + list(sources)]
esource = esource.melt(id_vars="year",
                             var_name="source",
                             value_name="share").dropna()
esource["source"] = esource["source"].map(sources)
highlight = alt.selection_point(fields=["source"], bind="legend")

Achart = alt.Chart(esource, title=f"Where {country}'s electricity origin by source").mark_line(point=True, strokeWidth=3).encode(
    x=alt.X("year:Q", title="Year", axis=alt.Axis(format="d")),
    y=alt.Y("share:Q", title="Share of Electricity (%)"),
    color=alt.Color("source:N", title="Energy source (click to highlight)",
        scale=alt.Scale(domain=list(sources.values()),
                        range=["#DBAC11", "#db782c", "#461111", "#ae0d3b",
                               "#7c18ba", "#81c942", "#edc948"])),
    opacity=alt.condition(highlight, alt.value(1), alt.value(0.15)),
    tooltip=[alt.Tooltip("source:N", title="Source"),
             alt.Tooltip("year:Q", title="Year"),
             alt.Tooltip("share:Q", title="Share (%)", format=".1f")],
).add_params(highlight)
st.altair_chart(Achart, use_container_width=True)

#chart 2
st.header("How close is the United States to its 2035 goal?")
usa = df[df["country"] == "United States"][["year", "low_carbon_share_elec"]].dropna()
usa = usa.sort_values("year")
usa["type"] = "Actual"

last = usa.iloc[-1]
goal = pd.DataFrame({
    "year": [last["year"], 2035],
    "low_carbon_share_elec": [last["low_carbon_share_elec"], 100],
    "type": ["Needed to reach the 2035 goal", "Needed to reach the 2035 goal"],
})

goal_data = pd.concat([usa, goal])

Bchart = alt.Chart(goal_data, title="U.S. electricity from low-carbon sources vs. the 2035 goal").mark_line(
    point=True, strokeWidth=3).encode(
    x=alt.X("year:Q", title="Year", axis=alt.Axis(format="d")),
    y=alt.Y("low_carbon_share_elec:Q", title="Low-carbon share of electricity (%)",
            scale=alt.Scale(domain=[0, 100])),
    color=alt.Color("type:N", title=None,
        scale=alt.Scale(domain=["Actual", "Needed to reach the 2035 goal"],
                        range=["#eb1d0a", "#0dd60a"])),
    tooltip=[alt.Tooltip("year:Q", title="Year"),
             alt.Tooltip("low_carbon_share_elec:Q", title="Low-carbon share (%)", format=".1f")],
).properties(height=500)

st.altair_chart(Bchart, use_container_width=True)


#chart 3
paris = ["United States", "United Kingdom", "Australia", "India", "China", "Mexico", "Canada",
         "Germany", "France", "Sweden",  "Brazil", "Japan" "South Korea",]
compare = df[df["country"].isin(paris)][["country", "year", "low_carbon_share_elec"]].dropna()

recent = compare.groupby("country")["year"].max().min()
compare = compare[compare["year"] == recent]

compare["group"] = (compare["country"] == "United States").map(
    {True: "United States", False: "Other countries"})

Cchart = alt.Chart(compare, title=f"Share of electricity from low-carbon sources, {int(latest)}").mark_bar().encode(
    x=alt.X("low_carbon_share_elec:Q", title="Low-carbon share of electricity (%)",
            scale=alt.Scale(domain=[0, 100])),
    y=alt.Y("country:N", title="Country", sort="-x"),
    color=alt.Color("group:N", title=None,
        scale=alt.Scale(domain=["United States", "Other countries"],
                        range=["#068d2a", "#d4d6d3"])),
    tooltip=[alt.Tooltip("country:N", title="Country"),
             alt.Tooltip("low_carbon_share_elec:Q", title="Low-carbon share (%)", format=".1f")],
).properties(height=450)

st.altair_chart(Cchart, use_container_width=True)