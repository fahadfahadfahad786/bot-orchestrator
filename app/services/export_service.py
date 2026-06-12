import pandas as pd
import json
import os
from datetime import datetime


class ExportService:
    def __init__(self):
        self.export_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'exports'
        )
        os.makedirs(self.export_dir, exist_ok=True)

    def export(self, data: list, format_type: str = 'csv') -> str:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        ext = 'xlsx' if format_type == 'excel' else format_type
        filepath = os.path.join(self.export_dir, f"export_{timestamp}.{ext}")

        # Remove internal fields
        skip = {'id', 'bot_id', 'source'}
        clean = [{k: v for k, v in row.items() if k not in skip} for row in data]

        if format_type == 'csv':
            pd.DataFrame(clean).to_csv(filepath, index=False)
        elif format_type == 'json':
            with open(filepath, 'w') as f:
                json.dump(clean, f, indent=2)
        elif format_type == 'excel':
            pd.DataFrame(clean).to_excel(filepath, index=False)
        else:
            raise ValueError(f"Unknown format: {format_type}")

        return filepath
