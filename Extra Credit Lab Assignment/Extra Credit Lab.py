#######################################################################
# Extra Credit: Lab Assignment
#---------------------------------------------------------------------#
# HSC 4933 # Python for Health Analytics
#---------------------------------------------------------------------#
# Odelia Asher # oasher@usf.edu # 12/2/2026
#######################################################################

"""This script analyzes the spatial distribution of Sudden Infant Death Syndrome (SIDS) in
North Carolina counties using Global Moran's I and Local Indicators of Spatial Association (LISA).
It creates choropleth maps, identifies spatial clusters and analyses spatial autocorrelation.
"""

# Import libraries
import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import libpysal
from libpysal.weights import Queen
import esda

SEED = 2026
nc = gpd.read_file(libpysal.examples.get_path("sids2.shp")).set_crs("EPSG:4267")
nc = nc[["NAME", "BIR74","SID74","geometry"]].copy()      # NAME = county name, BIR74 = live births, SID74 = SID deaths
nc.head()

# Part 1:
# Create a column rate74 of SIDS death per 1000 live births
nc["rate74"] = (nc ["SID74"]/ nc ["BIR74"]) * 1000

# Create Map 1
fig, ax = plt.subplots(figsize = (12,5))
nc.plot (column = "rate74",scheme="quantiles", k=5, cmap = "Reds", legend = True, ax = ax)

# Add a title
ax.set_title ("Rate of SIDS deaths per 1000 live births in North Carolina")

# Save map
plt.savefig("Map 1",dpi=300)

# Part 2:
# Build the weights (w) with Queen and row standardize them
w = Queen.from_dataframe(nc)
w.transform = "R"

# Print the average number of neighbors
print (f"Average number of neighbors: {w.mean_neighbors}")

# Part 3:
# Create Moran's I.
np.random.seed(SEED)
moran = esda.Moran(nc["rate74"], w)

# Print both Moran's I and the p-value
print (f"Moran's: {moran.I}")
print(f"P-value: {moran.p_sim}")

# Part 4:
lisa = esda.Moran_Local(nc["rate74"],w,seed=SEED)

# Use standard LISA labeling code and print how many counties fall in each of the four categories
LISA_categories = {1: "HH",
                   2: "LH",
                   3: "LL",
                   4: "HL"}

nc["lisa"] = "Not significant"
for q, label in LISA_categories.items():
    nc.loc[(lisa.q == q) & (lisa.p_sim < 0.05),"lisa"] = label

print(nc["lisa"].value_counts()) # Prints number of counties in each category

# Map colors
colors = {"HH": "#D7191c",
          "LH":"#abd9e9",
          "LL":"#2c7bb6",
          "HL":"#fdae61",
          "Not significant":"#eeeeee"}

# Create Map 2
fig,ax = plt.subplots(figsize=(12,5))
nc.plot(color = nc["lisa"].map(colors),
        edgecolor="white",
        linewidth=0.5,
        ax = ax)
counts = nc["lisa"].value_counts()
handles = [Patch(facecolor=c,edgecolor="#999999", label=f"{k}({counts.get(k,0)})")
           for k,c in colors.items()]
ax.legend(handles=handles,title= "LISA Clusters", loc="lower left")

# Save map
plt.savefig("Map 2",dpi=300)

# Print the names, labels, and rates of all significant counties (p<0.05)
nc["p_value"] = lisa.p_sim
significant = nc[nc["p_value"] < 0.05]
print(significant[["NAME","lisa", "rate74"]])

# Display maps
plt.show()