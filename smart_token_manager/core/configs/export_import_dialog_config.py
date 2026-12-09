# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
from smart_token_manager.core.configs.base_config import BaseConfig


class ExportImportDialogConfig(BaseConfig):
    def __init__(self):
        super().__init__()
        self.export_text = (
            "Export token records to a JSON file. "
            "The file contains public keys, descriptions and coordinates. "
            "No tokens and no secret phrases are exported."
        )
        self.import_text = (
            "Import token records from a JSON file. "
            "The file must contain records in the same format as the export. "
            "Records with an existing identifier or with identical coordinates are skipped."
        )
