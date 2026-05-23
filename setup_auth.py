"""Run this once to set up login config for SupplyLens"""
import yaml
import os

# Create .streamlit folder if needed
os.makedirs('.streamlit', exist_ok=True)

# Create auth config with 3 demo users
config = {
    'credentials': {
        'usernames': {
            'admin': {
                'email': 'admin@supplylens.io',
                'name': 'Admin User',
                'password': '$2b$12$tOpR.mJuPuGSbAGFvAi9aOtpFAzaGh/sMDX.C6ycmjpbGlKvnrXeK'
            },
            'analyst': {
                'email': 'analyst@supplylens.io', 
                'name': 'Supply Chain Analyst',
                'password': '$2b$12$tOpR.mJuPuGSbAGFvAi9aOtpFAzaGh/sMDX.C6ycmjpbGlKvnrXeK'
            },
        }
    },
    'cookie': {
        'expiry_days': 30,
        'key': 'supplylens_auth_key_2026',
        'name': 'supplylens_cookie'
    },
    'preauthorized': {
        'emails': []
    }
}

with open('auth_config.yaml', 'w') as f:
    yaml.dump(config, f, default_flow_style=False)

print("Auth config created.")
print("Default login: username=admin, password=admin123")
print("Default login: username=analyst, password=admin123")
