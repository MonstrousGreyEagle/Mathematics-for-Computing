from fractions import Fraction
from pathlib import Path
import sys

import pytest

# Direct execution puts tests/ rather than the repository root on sys.path.
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from cnbu_la.vectors import add,dot,lin_comb,to_sparse,bits_add,bag_of_words
from cnbu_la.geometry import norm1,norm2,norm_inf,cosine_similarity,hamming,project,nearest
from cnbu_la.matrices import mat_vec,mat_mul,mat_pow,matrix_of
from cnbu_la.transforms import rotation,scaling,shear_x,reflection_x,det2
from cnbu_la.systems import solve,det,inverse,null_space,dependency,coordinates
from cnbu_la.apps.network import adjacency_matrix,count_walks,hops_needed,flow_system,solve_flows
from cnbu_la.apps.ml import dense_layer,least_squares,most_similar
from cnbu_la.apps.security import encode,syndrome,correct,decode,avalanche_sha256,linear_hash
from cnbu_la.modular import inverse_mod,NotInvertibleError,count_invertible_2x2,count_involutory_2x2,gauss_jordan_mod,count_gl2_formula
from cnbu_la.hill import blocks,encrypt,decrypt,known_plaintext_attack
from experiments.b3_unit_balls import _disagreement_counts,_unit_ball_point


def test_vectors_geometry_and_representations():
    assert lin_comb([2,-1],[[1,0,2],[3,1,-1]])==[-1,-1,5]
    assert dot([1,2,3],[4,5,6])==32 and to_sparse([0,0,3,0,1])=={2:3,4:1}
    assert bits_add(0b1011,0b0110)==0b1101
    assert bag_of_words('the cat sat on the mat',['the','cat','dog','mat'])==[2,1,0,1]
    assert (norm1([3,-4]),norm2([3,-4]),norm_inf([3,-4]))==(7,5,4)
    assert hamming('10110','11100')==2 and project([1,2,3],[1,1,1])==[Fraction(2),Fraction(2),Fraction(2)]
    assert nearest([0,0],{'A':[3,0],'B':[2,2]},'1')=='A'
    assert nearest([0,0],{'A':[1,0],'B':[-1,0]},'2')=='B'
    with pytest.raises(ValueError): cosine_similarity([0],[1])


def test_matrix_transform_and_system_checkpoints():
    assert matrix_of(lambda v:[v[0]+v[1],2*v[0]],2)==[[1,1],[2,0]]
    assert mat_pow([[1,1],[1,0]],10)[0][1]==55
    assert det2(scaling(2,3))==6 and det2(shear_x(1.5))==1 and det2(reflection_x())==-1
    assert mat_vec(rotation(90),[1,0])[1]==pytest.approx(1)
    A=[[2,1,-1],[-3,-1,2],[-2,1,2]]
    assert solve(A,[8,-11,-3]).x==[2,3,-1] and det(A)==-1
    s=solve([[1,2,3],[2,4,6]],[6,12])
    assert s.status=='infinite' and s.x==[6,0,0] and s.null_basis==[[-2,1,0],[-3,0,1]]
    assert solve([[1,1],[2,2]],[2,5]).status=='none'
    assert inverse([[4,7],[2,6]])==[[Fraction(3,5),Fraction(-7,10)],[Fraction(-1,5),Fraction(2,5)]]
    assert dependency([[1,2,3],[4,5,6],[7,8,9]])==[1,-2,1]
    assert coordinates([3,5],[[1,1],[1,-1]])==[4,-1]
    assert coordinates([0,0],[])==[]
    with pytest.raises(ValueError): coordinates([1,0],[])
    assert len(null_space([[1,2,3],[2,4,6]]))==2


def test_applications_and_modular_cipher():
    A=adjacency_matrix(4,[(0,1),(0,2),(1,2),(1,3),(2,3)])
    assert tuple(count_walks(A,2)[i][i] for i in range(4))==(2,3,3,2)
    assert count_walks(A,3)[0][3]==2 and hops_needed(A,0,3)==2
    assert dense_layer([[1,0,-1],[2,0,1]],[1,2,3],[.5,-1])==[0,4]
    assert least_squares([[1,1],[1,2],[1,3],[1,4]],[1,3,2,5])==[0,Fraction(11,10)]
    assert most_similar([5,4,0,1],{'Binh':[4,5,1,0],'Chi':[1,0,5,4]})[0]=='Binh'
    assert encode([1,0,1,1])==[1,0,1,1,0,1,0]
    assert syndrome([1,0,0,1,0,1,0])==[0,1,1]
    assert correct([1,0,0,1,0,1,0])==([1,0,1,1,0,1,0],2)
    assert avalanche_sha256(b'CNBU101',0)==122
    assert inverse_mod([[3,3],[2,5]],26)==[[15,17],[20,9]]
    assert encrypt('HELP',[[3,3],[2,5]])=='HIAT'
    assert decrypt('HIAT',[[3,3],[2,5]])=='HELP'
    assert known_plaintext_attack('HELP','HIAT',2)==[[3,3],[2,5]]
    with pytest.raises(NotInvertibleError,match='gcd'): encrypt('HELLO',[[2,4],[1,2]])
    with pytest.raises(ValueError,match='multiple'): decrypt('ABC',[[3,3],[2,5]])
    with pytest.raises(ValueError): known_plaintext_attack('A','A',0)
    assert count_invertible_2x2(2)==6 and count_invertible_2x2(13)==26208
    assert [count_involutory_2x2(n) for n in (2,13,26)]==[4,184,736]
    with pytest.raises(ValueError): count_invertible_2x2(1)


def test_remaining_handout_checkpoints():
    directed=adjacency_matrix(5,[(0,1),(1,2),(2,3),(3,4),(4,0),(0,2)],directed=True)
    assert hops_needed(directed,3,1)==3 and hops_needed(directed,1,0)==4
    nodes={'A':(300,100),'B':(200,400),'C':(500,300),'D':(100,300)}
    links=[('A','B'),('B','C'),('C','D'),('D','A')]
    flow=solve_flows(nodes,links)
    assert flow.status=='infinite' and flow.x==[200,0,200,0]
    assert flow.null_basis==[[1,1,1,1]]
    assert decode([1,0,0,1,0,1,0])==[1,0,1,1]
    assert linear_hash([[1,0,1],[0,1,1]],[1,0,1])==[0,1]
    K=[[6,24,1],[13,16,10],[20,17,15]]
    assert encrypt('ACT',K)=='POH' and encrypt('CAT',K)=='FIN'
    assert inverse_mod(K,26)==[[8,5,10],[21,8,21],[21,12,8]]
    cipher='NIFUPYWUBHAFAGBXEHMULLBF'
    assert encrypt('MATHEMATICSFORCOMPUTING',K)==cipher
    assert known_plaintext_attack('MATHEMATICSFORCOMPUTING',cipher,3)==K
    B=[[2,13],[13,2]]
    assert inverse_mod(B,26)==[[20,13],[13,20]]
    with pytest.raises(ValueError,match='unit pivot'): gauss_jordan_mod(B,26)
    assert [count_gl2_formula(p) for p in (2,3,5,7,13)]==[6,48,480,2016,26208]
    assert all(count_invertible_2x2(n)==count_gl2_formula(n) for n in range(2,31))


def test_b3_seeded_experiment_checkpoint():
    assert list(_disagreement_counts().values())==[101,107,199,264]


def test_formula_and_contract_regressions():
    # A p-unit-ball boundary uses exponent 2/p; p=1/2 gives the p=1/2 curve.
    x,y=_unit_ball_point(3.141592653589793/4,.5)
    assert x==pytest.approx(.25) and y==pytest.approx(.25)
    with pytest.raises(ValueError): mat_pow([[1]],1.5)
    with pytest.raises(ValueError): blocks([1,2],2.5)
    with pytest.raises(ValueError): hops_needed([[0,1],[1,0]],0,1,-1)
    incidence,_=flow_system(['A'],[('A','A')])
    assert incidence==[[0]]


if __name__ == "__main__":
    raise SystemExit(pytest.main([str(Path(__file__)), *sys.argv[1:]]))
