import sys;sys.path.insert(0,'/home/user/eck/tools/tripo')
import numpy as np;from medida import Foto
def px(F,P):Q=(np.atleast_2d(P)-F.o)/1000@F.R.T;return Q[:,:2]/Q[:,2:]*F.f+F.pp
