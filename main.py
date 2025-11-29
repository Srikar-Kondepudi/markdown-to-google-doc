#!/usr/bin/env python3
"""
Markdown to Google Doc Converter
Standalone Python script version
"""

import os
import re
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Scopes required for Google Docs and Drive APIs
SCOPES = ['https://www.googleapis.com/auth/documents',
          'https://www.googleapis.com/auth/drive.file']

# Credentials file name
CREDENTIALS_FILE = 'credentials.json'
TOKEN_FILE = 'token.json'

# Markdown file to convert
MARKDOWN_FILE = 'meeting_notes.md'

# Output document name
DOCUMENT_NAME = 'Product Team Sync - May 15, 2023'


def authenticate_google_api():
    """
    Authenticate and return Google Docs API service object.
    Handles OAuth 2.0 flow and token management.
    """
    creds = None
    
    # Check if token.json exists (stored credentials)
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    
    # If there are no valid credentials, request authorization
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            # Refresh expired token
            creds.refresh(Request())
        else:
            # Start OAuth flow
            if not os.path.exists(CREDENTIALS_FILE):
                raise FileNotFoundError(
                    f"Credentials file '{CREDENTIALS_FILE}' not found. "
                    "Please download it from Google Cloud Console."
                )
            
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save credentials for next run
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())
    
    return build('docs', 'v1', credentials=creds)


def load_markdown(file_path):
    """
    Load markdown content from file.
    
    Args:
        file_path: Path to markdown file
        
    Returns:
        List of lines from the markdown file
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.readlines()
    except FileNotFoundError:
        raise FileNotFoundError(f"Markdown file '{file_path}' not found.")
    except Exception as e:
        raise Exception(f"Error reading markdown file: {str(e)}")


def parse_markdown_to_requests(lines):
    """
    Parse markdown lines into Google Docs API requests.
    
    Args:
        lines: List of markdown lines
        
    Returns:
        List of insertText and updateTextStyle requests
    """
    requests = []
    current_index = 1  # Google Docs API uses 1-based indexing
    in_footer = False
    
    # Track if we're in the footer section (after ---)
    footer_started = False
    
    for i, line in enumerate(lines):
        original_line = line
        line = line.rstrip('\n')
        
        # Check if we've reached the footer separator
        if line.strip() == '---':
            footer_started = True
            continue
        
        # Skip empty lines but add them to maintain spacing
        if not line.strip():
            requests.append({
                'insertText': {
                    'location': {'index': current_index},
                    'text': '\n'
                }
            })
            current_index += 1
            continue
        
        # Determine if we're in footer section
        if footer_started:
            in_footer = True
        
        # Parse headings
        if line.startswith('# '):
            # H1 heading
            text = line[2:].strip()
            requests.append({
                'insertText': {
                    'location': {'index': current_index},
                    'text': text + '\n'
                }
            })
            requests.append({
                'updateParagraphStyle': {
                    'range': {
                        'startIndex': current_index,
                        'endIndex': current_index + len(text)
                    },
                    'paragraphStyle': {
                        'namedStyleType': 'HEADING_1'
                    },
                    'fields': 'namedStyleType'
                }
            })
            current_index += len(text) + 1
            
        elif line.startswith('## '):
            # H2 heading
            text = line[4:].strip()
            requests.append({
                'insertText': {
                    'location': {'index': current_index},
                    'text': text + '\n'
                }
            })
            requests.append({
                'updateParagraphStyle': {
                    'range': {
                        'startIndex': current_index,
                        'endIndex': current_index + len(text)
                    },
                    'paragraphStyle': {
                        'namedStyleType': 'HEADING_2'
                    },
                    'fields': 'namedStyleType'
                }
            })
            current_index += len(text) + 1
            
        elif line.startswith('### '):
            # H3 heading
            text = line[4:].strip()
            requests.append({
                'insertText': {
                    'location': {'index': current_index},
                    'text': text + '\n'
                }
            })
            requests.append({
                'updateParagraphStyle': {
                    'range': {
                        'startIndex': current_index,
                        'endIndex': current_index + len(text)
                    },
                    'paragraphStyle': {
                        'namedStyleType': 'HEADING_3'
                    },
                    'fields': 'namedStyleType'
                }
            })
            current_index += len(text) + 1
            
        # Parse checkboxes (action items)
        elif re.match(r'^- \[ \]', line):
            # Checkbox item
            text = line[6:].strip()  # Remove '- [ ] ' prefix
            requests.append({
                'insertText': {
                    'location': {'index': current_index},
                    'text': text + '\n'
                }
            })
            
            # Add checkbox
            requests.append({
                'insertParagraphBullets': {
                    'range': {
                        'startIndex': current_index,
                        'endIndex': current_index + len(text)
                    },
                    'bulletPreset': 'BULLET_CHECKBOX'
                }
            })
            
            # Format @mentions in the text
            format_mentions(requests, current_index, text, current_index)
            
            current_index += len(text) + 1
            
        # Parse regular bullet points
        elif line.startswith('- ') or line.startswith('* '):
            # Determine nesting level
            indent_level = 0
            stripped = line.lstrip()
            indent_chars = len(line) - len(stripped)
            
            # Count spaces (assuming 2 spaces per level)
            if indent_chars > 0:
                indent_level = indent_chars // 2
            
            # Remove bullet marker
            text = stripped[2:].strip()
            
            requests.append({
                'insertText': {
                    'location': {'index': current_index},
                    'text': text + '\n'
                }
            })
            
            # Add bullet point with appropriate nesting
            if indent_level == 0:
                requests.append({
                    'createParagraphBullets': {
                        'range': {
                            'startIndex': current_index,
                            'endIndex': current_index + len(text)
                        },
                        'bulletPreset': 'BULLET_DISC_CIRCLE_SQUARE'
                    }
                })
            else:
                # Nested bullet
                requests.append({
                    'createParagraphBullets': {
                        'range': {
                            'startIndex': current_index,
                            'endIndex': current_index + len(text)
                        },
                        'bulletPreset': 'BULLET_DISC_CIRCLE_SQUARE'
                    }
                })
            
            # Format @mentions in the text
            format_mentions(requests, current_index, text, current_index)
            
            current_index += len(text) + 1
            
        else:
            # Regular paragraph text
            text = line.strip()
            if text:
                requests.append({
                    'insertText': {
                        'location': {'index': current_index},
                        'text': text + '\n'
                    }
                })
                
                # Format @mentions
                format_mentions(requests, current_index, text, current_index)
                
                # Apply footer formatting if in footer section
                if in_footer:
                    requests.append({
                        'updateTextStyle': {
                            'range': {
                                'startIndex': current_index,
                                'endIndex': current_index + len(text)
                            },
                            'textStyle': {
                                'italic': True,
                                'foregroundColor': {
                                    'color': {
                                        'rgbColor': {
                                            'red': 0.5,
                                            'green': 0.5,
                                            'blue': 0.5
                                        }
                                    }
                                }
                            },
                            'fields': 'italic,foregroundColor'
                        }
                    })
                
                current_index += len(text) + 1
    
    return requests


def format_mentions(requests, start_index, text, base_index):
    """
    Format @mentions in text with bold and blue color.
    
    Args:
        requests: List to append formatting requests to
        start_index: Starting index of the text
        text: Text to search for @mentions
        base_index: Base index for calculations
    """
    # Find all @mentions using regex
    mention_pattern = r'@(\w+)'
    matches = list(re.finditer(mention_pattern, text))
    
    for match in matches:
        mention_start = base_index + match.start()
        mention_end = base_index + match.end()
        
        # Apply bold and blue formatting
        requests.append({
            'updateTextStyle': {
                'range': {
                    'startIndex': mention_start,
                    'endIndex': mention_end
                },
                'textStyle': {
                    'bold': True,
                    'foregroundColor': {
                        'color': {
                            'rgbColor': {
                                'red': 0.0,
                                'green': 0.0,
                                'blue': 1.0
                            }
                        }
                    }
                },
                'fields': 'bold,foregroundColor'
            }
        })


def create_google_doc(service, title):
    """
    Create a new Google Doc.
    
    Args:
        service: Google Docs API service object
        title: Title of the document
        
    Returns:
        Document ID
    """
    try:
        doc = service.documents().create(body={'title': title}).execute()
        return doc.get('documentId')
    except HttpError as error:
        raise Exception(f"Error creating document: {error}")


def apply_requests(service, document_id, requests):
    """
    Apply batch update requests to the document.
    
    Args:
        service: Google Docs API service object
        document_id: ID of the document
        requests: List of update requests
    """
    try:
        # Process requests in batches (API limit is 100 requests per batch)
        batch_size = 100
        for i in range(0, len(requests), batch_size):
            batch = requests[i:i + batch_size]
            service.documents().batchUpdate(
                documentId=document_id,
                body={'requests': batch}
            ).execute()
            print(f"Applied batch {i // batch_size + 1} of {(len(requests) + batch_size - 1) // batch_size}")
    except HttpError as error:
        raise Exception(f"Error applying requests: {error}")


def main():
    """
    Main function to orchestrate the conversion process.
    """
    print("Markdown to Google Doc Converter")
    print("=" * 40)
    
    try:
        # Step 1: Authenticate
        print("\n1. Authenticating with Google API...")
        service = authenticate_google_api()
        print("✓ Authentication successful!")
        
        # Step 2: Load markdown
        print(f"\n2. Loading markdown from '{MARKDOWN_FILE}'...")
        lines = load_markdown(MARKDOWN_FILE)
        print(f"✓ Loaded {len(lines)} lines")
        
        # Step 3: Parse markdown
        print("\n3. Parsing markdown...")
        requests = parse_markdown_to_requests(lines)
        print(f"✓ Generated {len(requests)} API requests")
        
        # Step 4: Create document
        print(f"\n4. Creating Google Doc '{DOCUMENT_NAME}'...")
        document_id = create_google_doc(service, DOCUMENT_NAME)
        print(f"✓ Document created with ID: {document_id}")
        
        # Step 5: Apply formatting
        print("\n5. Applying formatting...")
        apply_requests(service, document_id, requests)
        print("✓ Formatting applied successfully!")
        
        # Step 6: Get document URL
        doc_url = f"https://docs.google.com/document/d/{document_id}/edit"
        print(f"\n✓ Conversion complete!")
        print(f"\nDocument URL: {doc_url}")
        print(f"\nYour document is available in your Google Drive.")
        
    except FileNotFoundError as e:
        print(f"\n✗ Error: {e}")
        print("\nPlease ensure:")
        print(f"  - {CREDENTIALS_FILE} exists in the current directory")
        print(f"  - {MARKDOWN_FILE} exists in the current directory")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()

