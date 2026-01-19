from app import create_app

app = create_app('development')
print(f"Type of app: {type(app)}")
print(f"Has test_client: {hasattr(app, 'test_client')}")
