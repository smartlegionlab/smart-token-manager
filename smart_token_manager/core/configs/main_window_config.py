# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
from smart_token_manager.core.configs.base_config import BaseConfig


class MainWindowConfig(BaseConfig):
    def __init__(self):
        super().__init__()

        self.help_text = f"""
<h3>Smart Token Manager Help {self.version}</h3>

<p><b>What this application does:</b></p>
<ul>
<li>Stores the description of a token, its public verification key, its length and
a list of coordinates</li>
<li>Never stores the token itself and never stores the secret phrase</li>
<li>Restores the token on demand from your secret phrase</li>
<li>Records are immutable except the description: create, restore, edit description, delete</li>
</ul>

<p><b>How a token is stored:</b></p>
<ol>
<li>The secret phrase is expanded into a private key and a public key (SHA-256 chaining)</li>
<li>For every token position the application derives a deterministic permutation of the
character set from the private key</li>
<li>The position of the token character inside that permutation is the coordinate</li>
<li>Stored data: public key, coordinates, description, creation timestamp</li>
</ol>

<p><b>How a token is restored:</b></p>
<ol>
<li>Enter the secret phrase for the selected record</li>
<li>The public key is derived again and compared with the stored one</li>
<li>If the keys match, the private key rebuilds every permutation and the coordinates
give back the original token</li>
</ol>

<p><b>Basic steps:</b></p>
<ol>
<li>Click <b>Add</b> and enter a description, the token and the secret phrase</li>
<li>Select a row and click <b>Get</b> to restore the token</li>
<li>Click <b>Edit</b> to change the description, the coordinates and the token stay the same</li>
<li>Click <b>Delete</b> to remove the record, the token stays restorable from the secret</li>
<li>Use <b>Tools -> Create desktop shortcut</b> to add a menu entry or a desktop launcher</li>
<li>Use <b>Export</b> and <b>Import</b> to move records to another device</li>
<li>Use <b>QR</b> to transfer a single record as a payload</li>
<li>Use <b>Tools -> Create desktop shortcut</b> to add the application to the menu or to the desktop</li>
</ol>

<p><b>Limits:</b></p>
<ul>
<li>Secret phrase: minimum 12 characters, case sensitive</li>
<li>Token: 1 to 1024 characters, printable ASCII including the space character</li>
<li>Description: up to 255 characters</li>
</ul>

<p><b>Important:</b></p>
<ul>
<li>A lost secret phrase means a lost token: there is no recovery mechanism</li>
<li>Only the description can be changed. The token, the coordinates and the secret phrase cannot</li>
<li>A record with identical coordinates cannot be added twice</li>
<li>Back up the tokens.json storage file</li>
<li>Test recovery on a non essential token before production use</li>
</ul>

<hr>
<p><b>Links:</b></p>
<p>
<a href="{self.project_url}" style="color: #2a82da;">GitHub Repository</a><br>
<a href="{self.project_url}/blob/master/DISCLAIMER.md" style="color: #2a82da;">DISCLAIMER</a><br>
<a href="{self.project_url}/issues" style="color: #2a82da;">Report Issues</a>
</p>
"""

        self.about_text = f"""
=====================================================================
  {self.app_name} {self.version}
=====================================================================

Desktop manager for deterministic token storage.
Tokens are never stored. Only the verification metadata is kept and
the token is restored on demand from the secret phrase.

---------------------------------------------------------------------
  STORAGE MODEL
---------------------------------------------------------------------

Public key       verification of the secret phrase
Token length     number of coordinates, not stored as a field
Coordinates      one rank per token character
Token            never stored
Secret phrase    never stored

---------------------------------------------------------------------
  SECURITY MODEL
---------------------------------------------------------------------

Proof of knowledge without exposure of the secret
Deterministic restoration: same secret and same coordinates
give the same token
Local processing: nothing leaves the device
Records are immutable except the description: create, restore, edit, delete

---------------------------------------------------------------------
  TECHNICAL FOUNDATION
---------------------------------------------------------------------

SHA-256 chaining for key derivation
Private key: 15 to 30 iterations, dynamic per secret
Public key: 45 to 60 iterations, dynamic per secret
Character set: 95 printable ASCII characters including space

---------------------------------------------------------------------
  STORAGE LOCATION
---------------------------------------------------------------------

Linux:   ~/.config/smart_token_manager/tokens.json
Windows: C:\\Users\\<user>\\.config\\smart_token_manager\\tokens.json

=====================================================================
  Copyright (c) {self.year}, {self.author}.
  All rights reserved. Licensed under BSD 3-Clause License
=====================================================================
"""

        self.short_cuts_text = """
==============================================================
  KEYBOARD SHORTCUTS
==============================================================

  F1               Show Help
  Ctrl + Q         Exit application
  Ctrl + N         Create new token record
  Ctrl + G         Restore token for the selected record
  Ctrl + Shift + E Edit the description of the selected record
  Ctrl + R         Show QR code for the selected record
  Del              Delete selected record
  Ctrl + E         Export records
  Ctrl + I         Import records
  F5               Refresh list
  Ctrl + F         Focus the search field
  Ctrl + Alt + S   Create a desktop shortcut
  Enter            Restore token for the selected record
  Ctrl + /         Keyboard shortcuts
  Ctrl + D         Show disclaimer
  Ctrl + L         Show license
  Ctrl + A         About
"""

        self.disclaimer_text = """
LEGAL DISCLAIMER

COMPLETE AND ABSOLUTE RELEASE FROM ALL LIABILITY

SOFTWARE PROVIDED "AS IS" WITHOUT ANY WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, AND NONINFRINGEMENT.

The copyright holder, contributors, and any associated parties EXPLICITLY DISCLAIM AND DENY ALL RESPONSIBILITY AND LIABILITY for:

1. ANY AND ALL DATA LOSS: Complete or partial loss of any data, files, configuration, or information whatsoever
2. ANY AND ALL SECURITY INCIDENTS: Unauthorized access, breaches, compromises, theft, or exposure of any sensitive information
3. ANY AND ALL FINANCIAL LOSSES: Direct, indirect, incidental, special, consequential, or punitive damages of any kind
4. ANY AND ALL OPERATIONAL DISRUPTIONS: Service interruptions, system failures, authentication issues, or denial of service
5. ANY AND ALL IMPLEMENTATION ISSUES: Bugs, errors, vulnerabilities, misconfigurations, incorrect usage, or compatibility problems
6. ANY AND ALL LEGAL OR REGULATORY CONSEQUENCES: Violations of laws, regulations, compliance requirements, or third-party terms of service
7. ANY AND ALL PERSONAL OR BUSINESS DAMAGES: Reputational harm, business interruption, loss of revenue, lost profits, or any other damages
8. ANY AND ALL THIRD-PARTY CLAIMS: Claims made by any other parties affected by software usage
9. ANY AND ALL SYSTEM DAMAGES: Hardware damage, software corruption, operating system instability, or data corruption

USER ACCEPTS FULL AND UNCONDITIONAL RESPONSIBILITY

By installing, accessing, cloning, forking, or using this software in any manner, you irrevocably agree that:

- You assume ALL risks associated with software usage
- You bear SOLE responsibility for your data, credentials, and system security
- You accept COMPLETE responsibility for all testing and validation before production use
- You are EXCLUSIVELY liable for compliance with all applicable laws and regulations
- You accept TOTAL responsibility for any and all consequences of usage
- You PERMANENTLY AND IRREVOCABLY waive, release, and discharge all claims against the copyright holder, contributors, distributors, and any associated entities

NO WARRANTY OF ANY KIND

This software comes with ABSOLUTELY NO GUARANTEES regarding:
- Security effectiveness or cryptographic strength
- Reliability, availability, or uptime
- Fitness for any particular purpose or use case
- Accuracy, correctness, or completeness
- Freedom from defects, vulnerabilities, or backdoors
- Compatibility with any specific hardware, software, or environment

NOT A PROFESSIONAL OR CERTIFIED SOLUTION

This software is provided for educational and experimental purposes. It is not:
- Professional advice or consultation of any kind
- A certified, audited, or validated product
- A guaranteed security solution
- Enterprise-grade or production-ready software
- Endorsed by any authority, organization, or standards body

FINAL AND BINDING AGREEMENT

Usage of this software constitutes your FULL AND UNCONDITIONAL ACCEPTANCE of this disclaimer. If you do not accept ALL terms and conditions, DO NOT USE, CLONE, FORK, OR DOWNLOAD THIS SOFTWARE.

BY PROCEEDING, YOU ACKNOWLEDGE THAT YOU HAVE READ THIS DISCLAIMER IN ITS ENTIRETY, UNDERSTAND ITS TERMS COMPLETELY, AND ACCEPT THEM WITHOUT RESERVATION OR EXCEPTION.
"""

        self.license_text = """
BSD 3-Clause License

Copyright (c) 2026, Alexander Suvorov

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this
   list of conditions and the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright notice,
   this list of conditions and the following disclaimer in the documentation
   and/or other materials provided with the distribution.

3. Neither the name of the copyright holder nor the names of its
   contributors may be used to endorse or promote products derived from
   this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
"""
