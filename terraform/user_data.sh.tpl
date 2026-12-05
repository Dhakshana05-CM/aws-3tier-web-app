#!/bin/bash
# Bootstraps the App Tier EC2 instance:
# installs Python, pulls app code, sets DB env vars, runs Flask via gunicorn as a service.

set -e
dnf update -y
dnf install -y python3-pip git

mkdir -p /opt/app
cd /opt/app

git clone https://github.com/Dhakshana05-CM/aws-3tier-web-app.git /tmp/repo
cp -r /tmp/repo/app/* /opt/app/
python3 -m pip install -r /opt/app/requirements.txt

# In real use: replace this with `git clone <your-repo>` or an S3 copy of the app/ folder.
# For now this expects the app files to be uploaded to S3 and pulled down, or baked into an AMI.
# Placeholder marker - see DEPLOYMENT_GUIDE.md step "Deploy app code to EC2".

cat > /opt/app/env.conf <<EOF
DB_HOST=${db_host}
DB_USER=${db_username}
DB_PASSWORD=${db_password}
DB_NAME=employee_directory
EOF

# systemd service so the app auto-restarts and starts on boot
cat > /etc/systemd/system/empapp.service <<'EOF'
[Unit]
Description=Employee Directory Flask App
After=network.target

[Service]
WorkingDirectory=/opt/app
EnvironmentFile=/opt/app/env.conf
ExecStart=/usr/bin/python3 -m gunicorn -w 2 -b 0.0.0.0:80 app:app
Restart=always

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable empapp
systemctl start empapp