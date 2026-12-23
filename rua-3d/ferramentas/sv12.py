# street centre lines of Setvalley 1 and 2, traced on the satellite picture (900-wide pixels)
import numpy as np
import math
CTRL=[((82,626),(-260,147.3)),((204,627),(-104,147.3)),((368,628.5),(104,147.3)),((533,630),(313.1,147.3)),((204,788),(-104,-59.3)),((368,788.5),(104,-59.3)),((575,834),(368.4,-116)),((491,889),(259,-194)),((214,932),(-88,-243))]
A_=np.array([[x,y,1] for (x,y),_ in CTRL],float);AF=np.linalg.lstsq(A_,np.array([q for _,q in CTRL],float),rcond=None)[0]
def g(p):p=np.asarray(p,float).reshape(-1,2);return np.column_stack([p,np.ones(len(p))])@AF
def inv(q):q=np.asarray(q,float).reshape(-1,2);return (q-AF[2])@np.linalg.inv(AF[:2])
