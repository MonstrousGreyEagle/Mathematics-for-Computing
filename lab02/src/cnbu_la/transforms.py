"""Two-dimensional linear transformations and polygon areas."""
import math
from .matrices import mat_vec
from .vectors import dot


def rotation(theta_deg):
    """Return ``[[cos θ,-sin θ],[sin θ,cos θ]]`` for θ in degrees. Cost: O(1).
Pre: theta_deg is a real angle in degrees.
Post: The matrix sends ``(x,y)`` to ``(x cosθ-y sinθ, x sinθ+y cosθ)``.
Raise: NULL."""
    t=math.radians(theta_deg); c=math.cos(t); s=math.sin(t)
    return [[c,-s],[s,c]]


def scaling(sx,sy):
    """Return ``diag(sx,sy)``. Cost: O(1).
Pre: sx and sy are real scale factors.
Post: Sends ``(x,y)`` to ``(sx*x,sy*y)``.
Raise: NULL."""
    return [[sx,0],[0,sy]]


def shear_x(k):
    """Return horizontal shear ``[[1,k],[0,1]]``. Cost: O(1).
Pre: k is a real shear factor.
Post: Sends ``(x,y)`` to ``(x+k*y,y)``.
Raise: NULL."""
    return [[1,k],[0,1]]


def reflection_x():
    """Return ``diag(1,-1)``, reflection across the x-axis. Cost: O(1).
Pre: None.
Post: Sends ``(x,y)`` to ``(x,-y)``.
Raise: NULL."""
    return [[1,0],[0,-1]]


def projection_onto(u):
    """Return orthogonal projection matrix onto span(u). Raises: ValueError if u=0. Cost: O(n^2).
Pre: u is a nonzero finite vector.
Post: Returns uu^T/(u·u)."""
    den=dot(u,u)
    if not den: raise ValueError("zero direction")
    return [[a*b/den for b in u] for a in u]


def det2(M):
    """Return determinant of a 2x2 matrix. Raises: ValueError on wrong shape. Cost: O(1).
Pre: M has exactly two rows and two columns.
Post: Returns M00*M11-M01*M10."""
    if len(M)!=2 or any(len(r)!=2 for r in M): raise ValueError("expected 2x2 matrix")
    return M[0][0]*M[1][1]-M[0][1]*M[1][0]


def apply(M,points):
    """Apply M to each 2D point. Raises: ValueError on shape mismatch. Cost: O(points).
Pre: M is 2x2 and every point has length 2.
Post: Returns the image of each point under M."""
    return [mat_vec(M,p) for p in points]


def signed_area(polygon):
    """Return ``1/2 sum_i (x_i*y_{i+1}-x_{i+1}*y_i)`` (shoelace formula). Cost: O(vertices).
Pre: polygon is an ordered sequence of 2D vertices.
Post: Returns its shoelace signed area.
Raise: NULL; fewer than three vertices yield zero."""
    if len(polygon)<3: return 0
    return sum(polygon[i][0]*polygon[(i+1)%len(polygon)][1]-polygon[(i+1)%len(polygon)][0]*polygon[i][1] for i in range(len(polygon)))/2
