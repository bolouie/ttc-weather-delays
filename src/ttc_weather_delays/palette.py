"""The site's colours, defined once (TTC brand colours), plus the "ttc" Plotly chart style.

Importing this module also makes "ttc" the default style for every Plotly chart.
"""

import plotly.graph_objects as go
import plotly.io as pio

INK = "#161616"  # the data: real delay minutes, ordinary bars on the model page
RED = "#DA251D"  # TTC Red: look here: what the story asks you to remember (5 am delay minutes on explore; snow and real-above-guess on model)
GREY = "#6D6E71"  # TTC Grey: ordinary (normal days, weekends, off-peak)
YELLOW = "#F8C300"  # TTC Line 1 Yellow: where riders feel it on the explore page (bad weather, weekdays, rush hour)
ORANGE = "#D9772F"  # TTC Line 5 Orange, darkened to pass 3:1 on white: the model's guess; accent on delay-minute tiles
BLUE = "#0082C9"  # TTC Line 3 Blue: accent on delay-count tiles
HIGHLIGHT_ROW = "#FEF3C7"  # light yellow background for the table row a takeaway is about
MUTED_TEXT = "#4B5563"  # quieter text, such as the labels under stat tile numbers
BORDER = "#E5E7EB"  # thin borders and chart gridlines
# Each subway line in its TTC line colour
LINE_COLOURS = {
    "Line 1 Yonge-University": "#F8C300",
    "Line 2 Bloor-Danforth": "#00923F",
    "Line 4 Sheppard": "#A21A68",
}

# Plotly's standard look, but on a white background with light grey gridlines
ttc_template = go.layout.Template(pio.templates["plotly"])
ttc_template.layout.paper_bgcolor = "white"
ttc_template.layout.plot_bgcolor = "white"
# Same typeface and text colour as the web page, so chart titles and axes match it
ttc_template.layout.font = dict(family="Archivo, Arial, sans-serif", color=INK)
for axis in (ttc_template.layout.xaxis, ttc_template.layout.yaxis):
    axis.gridcolor = BORDER
    axis.zerolinecolor = BORDER
pio.templates["ttc"] = ttc_template
pio.templates.default = "ttc"
