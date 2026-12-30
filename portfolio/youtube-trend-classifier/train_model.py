import os,glob,warnings
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score,precision_score,recall_score,f1_score,classification_report
warnings.filterwarnings("ignore")
BASE=os.path.dirname(os.path.abspath(__file__))
DATA=os.path.join(BASE,"data"); MODELS=os.path.join(BASE,"models")
os.makedirs(MODELS,exist_ok=True)
paths=glob.glob(os.path.join(DATA,"*_Trending.csv"))
if not paths: raise FileNotFoundError("ضع ملفات *_Trending.csv داخل data/")
parts=[]
for p in paths:
    x=pd.read_csv(p)
    x["country"]=os.path.basename(p).split("_")[0].upper()
    parts.append(x)
df=pd.concat(parts,ignore_index=True)
df["trending_date"]=pd.to_datetime(df.get("trending_date"),errors="coerce")
df["publish_time"]=pd.to_datetime(df.get("publish_time"),errors="coerce",utc=True)
df["publish_hour"]=df["publish_time"].dt.hour
df["publish_day"]=df["publish_time"].dt.dayofweek
df["trending_month"]=df["trending_date"].dt.month
for c in ["views","likes","dislikes","comments","category_id"]:
    if c in df: df[c]=pd.to_numeric(df[c],errors="coerce")
df["views_threshold"]=df.groupby("country")["views"].transform(lambda s:s.quantile(.75))
df["viral_status"]=(df["views"]>=df["views_threshold"]).astype(int)
for c in ["title","description","tags"]:
    if c not in df.columns: df[c]=""
    df[c]=df[c].fillna("").astype(str)
df["title_length"]=df["title"].str.len()
df["description_length"]=df["description"].str.len()
df["tags_count"]=df["tags"].apply(lambda s:0 if not s or s.lower()=="[none]" else len(s.split("|")))
num=["category_id","publish_hour","publish_day","trending_month","title_length","description_length","tags_count"]
cat=["country"]; features=num+cat
X=df[features]; y=df["viral_status"]
prep=ColumnTransformer([("num",Pipeline([("imp",SimpleImputer(strategy="median")),("scale",StandardScaler())]),num),
                       ("cat",Pipeline([("imp",SimpleImputer(strategy="most_frequent")),("oh",OneHotEncoder(handle_unknown="ignore"))]),cat)])
model=Pipeline([("prep",prep),("rf",RandomForestClassifier(n_estimators=300,max_depth=14,min_samples_leaf=2,class_weight="balanced",random_state=42,n_jobs=-1))])
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
model.fit(Xtr,ytr); pred=model.predict(Xte)
metrics={
    "accuracy": float(accuracy_score(yte,pred)),
    "precision": float(precision_score(yte,pred,zero_division=0)),
    "recall": float(recall_score(yte,pred,zero_division=0)),
    "f1": float(f1_score(yte,pred,zero_division=0)),
    "samples": int(len(df)),
    "test_samples": int(len(Xte))
}
joblib.dump(model,os.path.join(MODELS,"trend_model.joblib"))
joblib.dump(features,os.path.join(MODELS,"features.joblib"))
joblib.dump(metrics,os.path.join(MODELS,"metrics.joblib"))
print("MG Trend model saved:",os.path.join(MODELS,"trend_model.joblib"))
print(metrics); print(classification_report(yte,pred,zero_division=0))
