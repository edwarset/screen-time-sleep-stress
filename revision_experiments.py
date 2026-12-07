import pandas as pd, numpy as np, hashlib, sklearn
from sklearn.model_selection import RepeatedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, SplineTransformer
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import HistGradientBoostingRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_squared_error
from scipy.stats import t
from pathlib import Path
p=Path(__file__).with_name('sleep_mobile_stress_dataset_15000.csv'); d=pd.read_csv(p); y=d.stress_level.to_numpy(); X=d[['daily_screen_time_hours','sleep_quality_score']]; print('SHA256',hashlib.sha256(p.read_bytes()).hexdigest()); print('bounds',sum(y==1),sum(y==10)); print('versions',sklearn.__version__); print(d.select_dtypes('number').corr().stress_level)
models={'Linear':LinearRegression(),'Quadratic':make_pipeline(PolynomialFeatures(2),LinearRegression()),'Cubic':make_pipeline(PolynomialFeatures(3),LinearRegression()),'Additive spline':make_pipeline(SplineTransformer(n_knots=5),Ridge(alpha=0.1)),'HGB':HistGradientBoostingRegressor(random_state=42),'GB':GradientBoostingRegressor(random_state=42)}
rows=[]
for i,(tr,te) in enumerate(RepeatedKFold(n_splits=5,n_repeats=5,random_state=42).split(X)):
 for name,m in models.items():
  m.fit(X.iloc[tr],y[tr]); pred=m.predict(X.iloc[te]); actual=y[te]; clipped=np.clip(pred,1,10); rm=lambda a,b: np.sqrt(mean_squared_error(a,b)); rows.append(dict(fold=i,model=name,rmse=rm(actual,pred),clipped=rm(actual,clipped),boundary=rm(actual[(actual==1)|(actual==10)],clipped[(actual==1)|(actual==10)]),interior=rm(actual[(actual>1)&(actual<10)],clipped[(actual>1)&(actual<10)])))
r=pd.DataFrame(rows); r.to_csv(p.with_name('revision_fold_results.csv'),index=False); print(r.groupby('model').mean(numeric_only=True)); w=r.pivot(index='fold',columns='model',values='clipped'); print('corrected paired intervals vs HGB');
for c in w:
 a=w[c]-w.HGB; h=t.ppf(.975,24)*a.std()*np.sqrt(1/25+1/4); print(c,a.mean(),a.mean()-h,a.mean()+h)
