import pandas as pd

# Load only the first 100000 rows to avoid memory issues
df = pd.read_csv(r"C:\Users\user\Downloads\archive (6)\US_Accidents_March23.csv", nrows=100000)

# Check how many rows loaded
print("✅ Loaded rows:", len(df))

# Save that smaller portion into a new file
df.to_csv("US_Accidents_Sample.csv", index=False)

print("💾 Saved smaller file as US_Accidents_Sample.csv")
