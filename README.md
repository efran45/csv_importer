# Jira CSV Importer

Automatically monitor a directory for new CSV files and import them into Jira as issues.

## Features

- 🔍 Monitors a specified directory for new CSV files
- 📊 Automatically imports CSV data as Jira issues
- 📁 Archives processed files to prevent re-processing
- 🔄 Runs continuously in the background
- 📝 Comprehensive logging
- ⚙️ Configurable via environment variables

## Prerequisites

- Python 3.7 or higher
- Jira account with API access
- Jira API token

## Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/jira-csv-importer.git
cd jira-csv-importer
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create a Jira API token:
   - Go to https://id.atlassian.com/manage-profile/security/api-tokens
   - Click "Create API token"
   - Copy the generated token

## Configuration

Set the following environment variables:

```bash
export JIRA_URL="https://your-domain.atlassian.net"
export JIRA_EMAIL="your-email@example.com"
export JIRA_API_TOKEN="your-api-token"
export JIRA_PROJECT_KEY="PROJ"
export WATCH_DIRECTORY="/path/to/watch/folder"
```

Or create a `.env` file (recommended):

```bash
JIRA_URL=https://your-domain.atlassian.net
JIRA_EMAIL=your-email@example.com
JIRA_API_TOKEN=your-api-token
JIRA_PROJECT_KEY=PROJ
WATCH_DIRECTORY=/path/to/watch/folder
```

## CSV Format

Your CSV file should have the following columns:

| Column | Required | Description |
|--------|----------|-------------|
| summary | Yes | Brief description of the issue |
| description | No | Detailed description |
| issue_type | No | Type of issue (Task, Bug, Story, etc.) - defaults to "Task" |
| priority | No | Priority level (High, Medium, Low, etc.) |
| assignee | No | Username of the assignee |
| labels | No | Comma-separated labels |

### Example CSV

```csv
summary,description,issue_type,priority,assignee,labels
Fix login bug,Users cannot log in after password reset,Bug,High,john.doe,backend,urgent
Add dark mode,Implement dark mode theme,Task,Medium,jane.smith,frontend,enhancement
Update documentation,Update API documentation,Task,Low,,documentation
```

## Usage

Run the script:

```bash
python jira_csv_importer.py
```

The script will:
1. Monitor the specified directory for new CSV files
2. Automatically import each CSV file as Jira issues
3. Move processed files to a `processed/` subdirectory
4. Log all activities to `jira_importer.log`

Press `Ctrl+C` to stop the monitor.

## Running as a Service

### Linux (systemd)

Create a service file `/etc/systemd/system/jira-csv-importer.service`:

```ini
[Unit]
Description=Jira CSV Importer
After=network.target

[Service]
Type=simple
User=yourusername
WorkingDirectory=/path/to/jira-csv-importer
Environment="JIRA_URL=https://your-domain.atlassian.net"
Environment="JIRA_EMAIL=your-email@example.com"
Environment="JIRA_API_TOKEN=your-api-token"
Environment="JIRA_PROJECT_KEY=PROJ"
Environment="WATCH_DIRECTORY=/path/to/watch/folder"
ExecStart=/usr/bin/python3 /path/to/jira-csv-importer/jira_csv_importer.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start the service:
```bash
sudo systemctl enable jira-csv-importer
sudo systemctl start jira-csv-importer
```

### Windows (Task Scheduler)

1. Open Task Scheduler
2. Create a new task
3. Set trigger to "At startup"
4. Set action to run `python.exe` with argument path to `jira_csv_importer.py`

## Troubleshooting

### Connection Issues

If you see "Failed to connect to Jira":
- Verify your Jira URL is correct (include https://)
- Check your email and API token
- Ensure your Jira account has permission to create issues

### Import Issues

If issues aren't being created:
- Check the `jira_importer.log` file for error messages
- Verify your CSV format matches the expected columns
- Ensure the project key exists and you have access
- Check that issue types and priorities match your Jira configuration

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License - see LICENSE file for details

## Security Note

⚠️ Never commit your `.env` file or API tokens to version control. The `.gitignore` file is configured to exclude these files.
