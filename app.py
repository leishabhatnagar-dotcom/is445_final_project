import streamlit as st
import pandas as pd
import altair as alt
url = "https://nyc3.digitaloceanspaces.com/owid-public/data/energy/owid-energy-data.csv"
df = pd.read_csv(url)

st.markdown(f"""
Clean energy has been on our minds for decades. 
As climate change becomes a bigger threat each year,
it's fair to ask: what have countries actually done since they made 
their promises? The U.S. made several. In 2015, the Clean Power Plan 
set a goal to cut carbon pollution from power plants 32% by 2030, and
the U.S. joined the Paris Agreement alongside nearly every other 
country. In 2021, it set an even bigger goal: 100% carbon-pollution-f
free electricity by 2035. Then, in January 2026, 
the U.S. officially left the Paris Agreement. So, has America 
kept its promises? To find out, I looked at where the country's 
electricity actually comes from, using data from Our World in Data covering 2000 to 2024 
(2023 when comparing countries, the most recent year with complete data).
""")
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
st.markdown(f"""This chart shows where a country's electricity comes from, broken down by 
source. In 2000, coal made up about 51.7% of U.S. electricity. By 2023, it
had dropped to under 20% (14.9). But look at what took its place: natural gas 
grew from about 16.2% to 42.5%. Wind and solar grew too, but they 
started from almost zero and only began rising in the early 2010s. So we can confirm that the
U.S. did cut pollution, since natural gas burns cleaner than coal, 
but it mostly swapped one fossil fuel for another. If you want to investigate further, please try clicking a source 
in the legend to highlight it, or pick another country from the drop-down
menu to compare.
""")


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

st.markdown(f"""Now that we've seen how U.S. electricity has changed, how close is the country to its 2035 goal? This chart shows the share of U.S. electricity that came from low-carbon sources, and the path needed to reach the goal. Low-carbon electricity means power from sources that don't burn fossil fuels: wind, solar, hydro and nuclear. This is the closest measure to the 2035 promise. In 2024, the low-carbon share was 41.9%. The dashed green line shows the path the U.S. would need to reach 100% by 2035: a climb of about 58.1 percentage points in just 11 years. For comparison, from 2000 to 2024 the share rose only about 14.5 points. That's roughly half a point per year so far, compared with more than 5 points per year needed to meet the goal.
""")

#chart 3
paris = ["United States", "United Kingdom", "Australia", "India", "China", "Mexico", "Canada",
         "Germany", "France", "Sweden",  "Brazil", "Japan", "South Korea",]
compare = df[df["country"].isin(paris)][["country", "year", "low_carbon_share_elec"]].dropna()

recent = compare.groupby("country")["year"].max().min()
compare = compare[compare["year"] == recent]

compare["group"] = (compare["country"] == "United States").map(
    {True: "United States", False: "Other countries"})

Cchart = alt.Chart(compare, title=f"Share of electricity from low-carbon sources, {int(recent)}").mark_bar().encode(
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

st.markdown(f"""Closing a gap of 58.1 percentage points in 11 years would take a much faster 
pace than the U.S. has ever managed. But is the U.S. the only country falling behind?
This chart compares it with other big economies that signed the Paris
Agreement and are still part of it. In 2024, the U.S. ranked [#] 
out of 12 countries. Sweden led with 98.7% of its electricity 
from low-carbon sources. Countries like Sweden and France rank high
because they get most of their power from hydro and nuclear energy.
China and India rank below the U.S., largely because they still rely 
heavily on coal to keep up with fast-growing electricity demand.
""")

st.markdown(f"So, has America kept its promises? The answer is not so simple. The U.S. met its first goal from the Clean Power Plan early, mostly by switching from coal to natural gas. But that switch only goes so far, because gas is still a fossil fuel. Today, less than half of U.S. electricity comes from low-carbon sources, and reaching 100% by 2035 would require growth many times faster than in the past two decades. Meanwhile, the U.S. has stepped back from the Paris Agreement while other large economies remain in it. The data shows real progress, but also how far there still is to go.")