"""Two-dimensional linear transformations and polygon areas."""
import math
from .matrices import mat_vec
from .vectors import dot


def rotation(theta_deg):
    """Return counterclockwise rotation matrix in degrees. Cost: O(1).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    t=math.radians(theta_deg); c=math.cos(t); s=math.sin(t)
    return [[c,-s],[s,c]]


def scaling(sx,sy):
    """Return diagonal scaling matrix. Cost: O(1).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    return [[sx,0],[0,sy]]


def shear_x(k):
    """Return horizontal shear matrix. Cost: O(1).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    return [[1,k],[0,1]]


def reflection_x():
    """Return reflection across x-axis. Cost: O(1).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    return [[1,0],[0,-1]]


def projection_onto(u):
    """Return orthogonal projection matrix onto span(u). Raises: ValueError if u=0. Cost: O(n^2).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    den=dot(u,u)
    if not den: raise ValueError("zero direction")
    return [[a*b/den for b in u] for a in u]


def det2(M):
    """Return determinant of a 2x2 matrix. Raises: ValueError on wrong shape. Cost: O(1).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    if len(M)!=2 or any(len(r)!=2 for r in M): raise ValueError("expected 2x2 matrix")
    return M[0][0]*M[1][1]-M[0][1]*M[1][0]


def apply(M,points):
    """Apply M to each 2D point. Raises: ValueError on shape mismatch. Cost: O(points).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation."""
    return [mat_vec(M,p) for p in points]


def signed_area(polygon):
    """Return shoelace signed area. Cost: O(vertices).
Pre: Inputs satisfy the operation's mathematical domain and shape.
Post: Returns the result of the stated operation.
Raises: ValueError for invalid input when applicable; otherwise none."""
    if len(polygon)<3: return 0
    return sum(polygon[i][0]*polygon[(i+1)%len(polygon)][1]-polygon[(i+1)%len(polygon)][0]*polygon[i][1] for i in range(len(polygon)))/2
