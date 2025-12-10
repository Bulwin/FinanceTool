#!/bin/bash
echo "Creating admin user..."
cd backend
python3 init_admin.py
echo "Done! Admin user: admin / admin123"
echo "IMPORTANT: Change password after first login!"
