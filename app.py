import streamlit as st
import pandas as pd
import altair as alt
url = "https://nyc3.digitaloceanspaces.com/owid-public/data/energy/owid-energy-data.csv"
df = pd.read_csv(url)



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