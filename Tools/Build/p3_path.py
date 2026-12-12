p=load(G+'/AI/BP_PatrolPath'); var(p,'Points','vector[]'); BEL.compile_blueprint(p); BT_inv(p)
pins(p,'UserConstructionScript','Spline|SetSplinePoints')
try:
    write(p,'UserConstructionScript','''(fn ConstructionScript ()
  (if (> (Utilities|Array|Length $Points) 1)
    (Spline|SetSplinePoints :self $Path :Points $Points :CoordinateSpace "Local" :bUpdateSpline true)
    (Spline|SetClosedLoop :self $Path :bInClosedLoop true)))''')
except Exception as e: log(e)
v=load(G+'/AI/BP_PatrolPath'); done(p)
