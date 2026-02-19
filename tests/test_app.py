import pytest
from app import app, db
from models import Contact


@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['WTF_CSRF_ENABLED'] = False
    app.config['SECRET_KEY'] = 'test-secret'

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client
        with app.app_context():
            db.drop_all()


@pytest.fixture
def sample_contact_id(client):
    with app.app_context():
        contact = Contact(
            name="Test User",
            phone="123456789",
            type="Personal"
        )
        db.session.add(contact)
        db.session.commit()
        return contact.id


def test_index_page(client):
    response = client.get('/')
    assert response.status_code == 200


def test_add_contact(client):
    response = client.post('/add', data={
        'name': 'New User',
        'phone': '987654321',
        'type': 'Personal'
    }, follow_redirects=True)
    assert response.status_code == 200


def test_update_contact(client, sample_contact_id):
    response = client.post(f'/update/{sample_contact_id}', data={
        'name': 'Updated User',
        'phone': '111111111',
        'type': 'Work'
    }, follow_redirects=True)
    assert response.status_code == 200


def test_get_contacts_api(client, sample_contact_id):
    response = client.get('/api/contacts')
    assert response.status_code == 200
    assert b"Test User" in response.data


def test_create_contact_api(client):
    response = client.post('/api/contacts', json={
        'name': 'API User',
        'phone': '555555555',
        'type': 'Other'
    })
    assert response.status_code == 201


def test_get_nonexistent_contact(client):
    response = client.get('/api/contacts/999')
    assert response.status_code == 404
