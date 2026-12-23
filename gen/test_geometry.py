import os
import numpy as np
from mesh import Mesh, face_normals, transformed
from obj_io import load_obj
from raster import render
from rotation import rotation
from torus import torus


def outward(mesh: Mesh) -> bool:
    centers = mesh.vertices[mesh.faces].mean(1)
    dots = np.einsum('ij,ij->i', face_normals(mesh), centers)
    return bool((dots > 0).all())


def square(z: float) -> Mesh:
    """Unit square facing +z, centered on the origin."""
    v = np.array([[-.5, -.5, z], [.5, -.5, z], [.5, .5, z], [-.5, .5, z]])
    return Mesh(v, np.array([[0, 1, 2], [0, 2, 3]]))


def test_icosahedron_normals_point_outward():
    path = os.path.join(os.path.dirname(__file__), 'icosaedron.obj')
    assert outward(load_obj(path))


def test_torus_normals_point_away_from_tube_center():
    mesh = torus(1, 0.25, 16, 8)
    centers = mesh.vertices[mesh.faces].mean(1)
    ring = centers * [1, 1, 0]
    ring /= np.linalg.norm(ring, axis=1, keepdims=True)
    away = np.einsum('ij,ij->i', face_normals(mesh), centers - ring)
    assert (away > 0).all()


def test_square_facing_camera_covers_its_pixels_exactly():
    im = render(square(0), np.eye(3), 32, 16)
    assert (im[8:24, 8:24] == 1).all()
    assert (im > 0).sum() == 16 * 16


def test_back_facing_square_is_culled():
    flip = np.diag([1., -1., -1.])
    assert not render(square(0), flip, 32, 16).any()


def test_nearer_face_hides_farther_regardless_of_order():
    near = square(1)
    far = transformed(Mesh(square(0).vertices * 2, square(0).faces),
                      rotation([0, 1, 0], 0.3))
    both = Mesh(np.vstack([near.vertices, far.vertices]),
                np.vstack([near.faces, far.faces + 4]))
    im = render(both, np.eye(3), 32, 16)
    assert (im[8:24, 8:24] == 1).all()
    assert np.isclose(im[16, 2], np.cos(0.3))
