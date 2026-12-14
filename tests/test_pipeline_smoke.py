import numpy as np, pandas as pd, pytest, rasterio
from rasterio.transform import from_origin
from experiments.src.ingest_srtm import derive_terrain, derive_twi
from experiments.src.spatial_validation import spatial_group_ids, spatial_splits
from experiments.src.feature_fusion import fuse

def write_raster(path, arr, transform):
    profile=dict(driver="GTiff",height=arr.shape[0],width=arr.shape[1],count=1,dtype="float32",crs="EPSG:32643",transform=transform,nodata=-9999)
    with rasterio.open(path,'w',**profile) as dst: dst.write(arr.astype('float32'),1)

def test_terrain_derivatives():
    yy,xx=np.mgrid[0:10,0:10]; slope,aspect,valid=derive_terrain(2*xx+3*yy,30)
    assert valid.all() and np.isfinite(slope).all() and np.isfinite(aspect).all() and (slope>0).all()

def test_twi_shape_guard():
    with pytest.raises(ValueError): derive_twi(np.ones((3,3)),np.ones((2,3)),30)

def test_spatial_grouping():
    g=spatial_group_ids([100,5100,100],[100,100,5100],5000)
    assert len(set(g))==3

def test_spatial_cv_disjoint_groups():
    rows=[]
    for gx in range(5):
      for gy in range(4):
       for c in (0,1): rows.append(dict(longitude_or_x=gx*20000+100+c*100,latitude_or_y=gy*20000+100+c*100,flood_event=c))
    df=pd.DataFrame(rows); folds=list(spatial_splits(df,n_splits=5,block_size=5000))
    assert len(folds)==5
    for _,tr,te in folds:
      assert set(spatial_group_ids(df.longitude_or_x.iloc[tr],df.latitude_or_y.iloc[tr],5000)).isdisjoint(set(spatial_group_ids(df.longitude_or_x.iloc[te],df.latitude_or_y.iloc[te],5000)))
      assert df.flood_event.iloc[tr].nunique()==2 and df.flood_event.iloc[te].nunique()==2

def test_fusion_mechanics_with_fixture_only(tmp_path):
    tr=from_origin(500000,3500000,30,30); rd=tmp_path/'rasters'; rd.mkdir()
    for name,val in [('slope_rad.tif',.2),('twi.tif',5),('snow_cover.tif',.6),('precipitation.tif',12)]: write_raster(rd/name,np.full((4,4),val),tr)
    labels=np.zeros((4,4)); labels[0,0]=1; lp=tmp_path/'labels.tif'; write_raster(lp,labels,tr)
    out=tmp_path/'table.csv'; df=fuse(rd,lp,out)
    assert out.exists() and len(df)==16 and df.flood_event.sum()==1
