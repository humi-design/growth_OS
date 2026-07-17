# cPanel Deployment Guide for GrowthOS

This guide explains how to deploy GrowthOS on a cPanel server with Python support.

## Prerequisites

- cPanel with Python Application support
- MySQL database (via cPanel's MySQL Database Wizard)
- SSH access (optional but recommended)

## Deployment Methods

### Method 1: Using cPanel Python App Wizard (Recommended)

1. **Create MySQL Database**
   - Log into cPanel
   - Go to "MySQL Database Wizard"
   - Create a new database (e.g., `growthos_db`)
   - Create a user with full privileges
   - Note the credentials for later

2. **Upload Application Files**
   - Log into cPanel
   - Go to "File Manager"
   - Navigate to your domain's public_html or a subdirectory
   - Upload all GrowthOS files
   - Extract the ZIP file

3. **Setup Python Application**
   - In cPanel, go to "Setup Python App"
   - Click "Create Application"
   - Configure:
     - **Python version**: 3.9 or higher
     - **Application root**: `/home/username/growthos` (your path)
     - **Application URL**: `https://yourdomain.com` or subdirectory
     - **Application startup file**: `passenger_wsgi.py`
     - **Application entry point**: `application`
   - Click "Create"
   - cPanel will create a virtual environment automatically

4. **Install Dependencies**
   - In the Python App setup, click "Run pip install"
   - Or use the provided terminal:
   ```bash
   source ~/virtualenv/growthos/3.9/bin/activate
   pip install -r requirements.txt
   ```

5. **Configure Environment**
   - Edit the `.env` file with your settings:
   ```env
   DB_HOST=localhost
   DB_PORT=3306
   DB_NAME=growthos_db
   DB_USER=growthos_user
   DB_PASSWORD=your_password
   SECRET_KEY=your-secure-random-key
   FLASK_ENV=production
   ```

6. **Restart Application**
   - In cPanel Python App settings, click "Restart"

### Method 2: Manual Setup via SSH

1. **Connect via SSH**
   ```bash
   ssh username@yourserver.com
   cd ~/public_html
   ```

2. **Upload Files**
   ```bash
   # Upload via SCP
   scp -r growth_OS/* username@yourserver.com:~/growthos/
   ```

3. **Run Setup Script**
   ```bash
   cd ~/growthos
   bash setup_cpanel.sh
   ```

4. **Configure**
   ```bash
   nano .env  # Edit settings
   ```

5. **Run**
   ```bash
   source venv/bin/activate
   python run.py
   ```

## Directory Structure on cPanel

```
/home/username/
├── growthos/              # Application root
│   ├── app/               # Application code
│   ├── passenger_wsgi.py  # WSGI entry point
│   ├── .env               # Environment variables
│   ├── requirements.txt    # Python dependencies
│   ├── run.py            # Development runner
│   ├── .htaccess         # Apache config
│   └── venv/             # Virtual environment (created by cPanel)
├── logs/                  # Application logs
│   └── growthos.log
└── public_html/           # Web root (symlink or redirect)
    └── (static files if needed)
```

## Troubleshooting

### Application Not Starting

1. Check logs:
   ```bash
   cat ~/logs/growthos.log
   ```

2. Check passenger log:
   ```bash
   cat ~/passenger_logs/Python/growthos.log
   ```

3. Test manually:
   ```bash
   source ~/virtualenv/growthos/3.9/bin/activate
   cd ~/growthos
   python passenger_wsgi.py
   ```

### Database Connection Issues

1. Verify MySQL credentials in `.env`
2. Check if MySQL user has proper privileges
3. Test connection:
   ```bash
   mysql -u username -p database_name
   ```

### Permission Errors

```bash
chmod 755 ~/growthos
chmod 644 ~/growthos/.env
chmod 755 ~/growthos/passenger_wsgi.py
```

### Static Files Not Loading

Update `app/__init__.py` to serve static files correctly:

```python
app.static_url_path = '/static'
app.static_folder = 'app/static'
```

Or configure Apache to serve static files directly from `/static/`.

## Production Checklist

- [ ] Set `FLASK_ENV=production` in `.env`
- [ ] Generate a strong `SECRET_KEY`
- [ ] Configure SMTP settings for email
- [ ] Set up Ollama URL for AI features
- [ ] Enable HTTPS (cPanel auto-configures this)
- [ ] Set proper file permissions
- [ ] Configure backup for MySQL database
- [ ] Set up log rotation

## Security Notes

1. **Never commit `.env` to version control**
2. **Use strong passwords for database and admin account**
3. **Keep dependencies updated**: `pip install -r requirements.txt --upgrade`
4. **Regular backups**: Backup database and uploaded files

## cPanel Python App Configuration

If using cPanel's Python App feature, the virtual environment will be created at:
```
~/virtualenv/growthos/3.9/
```

To activate:
```bash
source ~/virtualenv/growthos/3.9/bin/activate
```

To install packages:
```bash
pip install -r requirements.txt
```

To run migrations (if using Flask-Migrate):
```bash
flask db upgrade
```

## Support

For issues specific to cPanel, refer to:
- [cPanel Python Documentation](https://docs.cpanel.net/ea4/python/)
- [Flask Deployment Guide](https://flask.palletsprojects.com/en/2.3.x/deploying/)
