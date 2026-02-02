#!/usr/bin/env python3
"""
Jira CSV Importer
Monitors a directory for new CSV files and automatically imports them into Jira.
"""

import time
import os
from pathlib import Path
import csv
from datetime import datetime
from jira import JIRA
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('jira_importer.log'),
        logging.StreamHandler()
    ]
)

class CSVHandler(FileSystemEventHandler):
    """Handles file system events for CSV files."""
    
    def __init__(self, jira_client, project_key, watched_dir):
        self.jira = jira_client
        self.project_key = project_key
        self.watched_dir = watched_dir
        self.processed_files = set()
        
    def on_created(self, event):
        """Called when a file or directory is created."""
        # Only process CSV files
        if event.is_directory or not event.src_path.endswith('.csv'):
            return
            
        filepath = event.src_path
        
        # Wait a moment to ensure file is fully written
        time.sleep(2)
        
        # Avoid processing the same file twice
        if filepath in self.processed_files:
            return
            
        logging.info(f"New CSV detected: {filepath}")
        self.import_csv_to_jira(filepath)
        self.processed_files.add(filepath)
        
    def import_csv_to_jira(self, filepath):
        """Import CSV file contents into Jira as issues."""
        try:
            issues_created = 0
            with open(filepath, 'r', encoding='utf-8') as file:
                csv_reader = csv.DictReader(file)
                
                for row_num, row in enumerate(csv_reader, start=2):
                    try:
                        # Customize these fields based on your CSV structure
                        issue_dict = {
                            'project': {'key': self.project_key},
                            'summary': row.get('summary', 'No summary provided'),
                            'description': row.get('description', ''),
                            'issuetype': {'name': row.get('issue_type', 'Task')},
                        }
                        
                        # Add optional fields if present
                        if 'priority' in row and row['priority']:
                            issue_dict['priority'] = {'name': row['priority']}
                        
                        if 'assignee' in row and row['assignee']:
                            issue_dict['assignee'] = {'name': row['assignee']}
                        
                        if 'labels' in row and row['labels']:
                            issue_dict['labels'] = [label.strip() for label in row['labels'].split(',')]
                        
                        # Create the issue
                        new_issue = self.jira.create_issue(fields=issue_dict)
                        logging.info(f"Created issue: {new_issue.key} (Row {row_num})")
                        issues_created += 1
                        
                    except Exception as e:
                        logging.error(f"Error creating issue from row {row_num}: {str(e)}")
                        continue
                    
            logging.info(f"Successfully imported {issues_created} issues from {filepath}")
            
            # Optional: Move processed file to archive
            archive_dir = Path(self.watched_dir) / 'processed'
            archive_dir.mkdir(exist_ok=True)
            archive_path = archive_dir / f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{Path(filepath).name}"
            os.rename(filepath, archive_path)
            logging.info(f"Moved processed file to: {archive_path}")
            
        except Exception as e:
            logging.error(f"Error importing {filepath}: {str(e)}")

def main():
    """Main function to start the CSV monitor."""
    # Configuration - consider using environment variables or config file
    JIRA_URL = os.getenv('JIRA_URL', "https://your-domain.atlassian.net")
    JIRA_EMAIL = os.getenv('JIRA_EMAIL', "your-email@example.com")
    JIRA_API_TOKEN = os.getenv('JIRA_API_TOKEN', "your-api-token")
    PROJECT_KEY = os.getenv('JIRA_PROJECT_KEY', "PROJ")
    WATCH_DIRECTORY = os.getenv('WATCH_DIRECTORY', "/path/to/watch/folder")
    
    # Validate configuration
    if "your-domain" in JIRA_URL or "your-email" in JIRA_EMAIL or "your-api-token" in JIRA_API_TOKEN:
        logging.error("Please configure your Jira credentials in environment variables or update the script")
        return
    
    # Ensure watch directory exists
    Path(WATCH_DIRECTORY).mkdir(parents=True, exist_ok=True)
    
    try:
        # Connect to Jira
        logging.info("Connecting to Jira...")
        jira = JIRA(
            server=JIRA_URL,
            basic_auth=(JIRA_EMAIL, JIRA_API_TOKEN)
        )
        logging.info(f"Successfully connected to Jira at {JIRA_URL}")
        
    except Exception as e:
        logging.error(f"Failed to connect to Jira: {str(e)}")
        return
    
    # Set up file watcher
    event_handler = CSVHandler(jira, PROJECT_KEY, WATCH_DIRECTORY)
    observer = Observer()
    observer.schedule(event_handler, WATCH_DIRECTORY, recursive=False)
    
    logging.info(f"Monitoring {WATCH_DIRECTORY} for CSV files...")
    logging.info("Press Ctrl+C to stop")
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        logging.info("Stopping monitor...")
    
    observer.join()
    logging.info("Monitor stopped")

if __name__ == "__main__":
    main()
