import os, json, re, time, pandas as pd
from google import genai

MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
CATS = [
 "Penal Code Offences (IPC)", "Criminal Procedure & Bail", "Motor Vehicles & Accident Claims",
 "Civil Suits & Property (CPC)", "Cheque Bounce (Negotiable Instruments)", "Family & Marriage",
 "Women & Child Protection", "Prohibition, Excise & Gambling", "Police & Public Order",
 "Narcotics & Drugs", "Electricity, Municipal & Utilities", "Tax, Customs & Court Fees",
 "Land, Tenancy & Revenue", "Railways & Transport Regulation", "Labour & Industrial",
 "Consumer & Commercial", "Other / Unclear"]

SYSTEM = f"""You classify Indian court case 'act' names (messy, user-typed, many spellings, some garbled) into exactly one category.
Categories: {json.dumps(CATS)}
Rules: use 'Other / Unclear' when the text is a fragment, a remedy, or ambiguous (e.g. 'U/O', 'Permanent Injunction').
Different spellings of the same Act must get the same category. State police/prohibition/gaming acts go to their matching category.
Return ONLY a JSON array, no prose: [{{"id": <act_id>, "category": "<one category exactly as listed>", "confidence": "high|medium|low"}}]"""

df = pd.read_csv(r"C:\ecourts\agg\acts_top700.csv")
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

def call(batch):
    items = [{"id": int(r.act_id), "name": str(r.act_name)} for r in batch.itertuples()]
    for attempt in range(5):
        try:
            r = client.models.generate_content(
                model=MODEL, contents=json.dumps(items, ensure_ascii=False),
                config={"system_instruction": SYSTEM, "response_mime_type": "application/json", "temperature": 0})
            txt = re.sub(r"^```(?:json)?|```$", "", r.text.strip(), flags=re.M).strip()
            return json.loads(txt)
        except Exception as e:
            print("  retry", attempt+1, str(e)[:250], flush=True)
            time.sleep(10 * (attempt + 1))
    return []

out = []
nb = (len(df) + 49) // 50
for i in range(0, len(df), 50):
    res = call(df.iloc[i:i+50]); out += res
    print(f"batch {i//50+1}/{nb}: {len(res)} labels", flush=True)
    time.sleep(6)

lab = pd.DataFrame(out).drop_duplicates("id").rename(columns={"id": "act_id"})
m = df.merge(lab, on="act_id", how="left")
print("\nActs with no label from the model:", int(m["category"].isna().sum()))
m["category"] = m["category"].where(m["category"].isin(CATS), "Other / Unclear")
m["confidence"] = m["confidence"].fillna("low")
m.to_csv(r"C:\ecourts\agg\acts_labeled.csv", index=False)

print("\nCases by category:")
print(m.groupby("category").agg(acts=("act_id","count"), cases=("cases","sum")).sort_values("cases", ascending=False).to_string())
print("\nConfidence:", m.confidence.value_counts().to_dict())

s = m.sample(50, random_state=42)[["act_id","act_name","category"]].rename(columns={"category":"ai_category"})
s["human_category"] = ""
s.to_csv(r"C:\ecourts\agg\acts_validation_sample.csv", index=False)
print("\nWrote acts_labeled.csv and acts_validation_sample.csv")
