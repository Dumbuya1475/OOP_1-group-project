# Digital Public Goods alignment notes

This section maps the course prototype to the Digital Public Goods Standard for discussion. It is not a claim of certification or DPG Registry recognition. The standard considers SDG relevance, open licensing, ownership, platform independence, documentation, data extraction, privacy and applicable laws, standards and best practices, and do-no-harm design. See the [Digital Public Goods Standard](https://www.digitalpublicgoods.net/standard).

| Area | ClassTrack evidence and remaining work |
| --- | --- |
| SDG relevance | Attendance records can help schools monitor participation in support of SDG 4 (Quality Education). Attendance alone does not demonstrate improved learning or educational outcomes. |
| Open licensing | The source is offered under GPL-3.0-only. The project group must confirm contributor agreement before publishing. Third-party dependencies keep their own licenses; PyQt6 is GPLv3 or commercial. |
| Clear ownership | The project is attributed to the ClassTrack Group Project contributors. Add the contributors' names and institution/course attribution before final submission. |
| Platform independence | Python, PostgreSQL, and Qt are available across operating systems, but this project is currently documented and packaged for Windows 11. A tested Linux/macOS setup remains future work. |
| Documentation | README, architecture notes, user manual, schema, and optional demo seed document setup, design, and use. |
| Data extraction | Attendance reports export as CSV, a non-proprietary format. CSV reports contain student identifiers and must be handled as sensitive data. |
| Privacy and applicable laws | The prototype minimizes fields to what attendance administration needs and uses account roles and password hashing. The school must identify and follow the laws and policies that apply to its deployment; no legal-compliance claim is made here. |
| Standards and best practices | SQL parameters are used for user data, relational constraints protect core records, passwords are hashed with PBKDF2-HMAC-SHA256, and database transactions save registers consistently. |
| Do no harm | Student accounts are not created; access is limited to administrators and assigned teachers in the application. Deployments still need a retention/deletion policy, secure device/database backups, staff procedures, and a way to report privacy or safeguarding concerns. |

## Deployment safeguards to complete before real student data

1. Agree on the lawful purpose and minimum data fields with the school.
2. Restrict and protect the `.env` file, database account, computer, and backups.
3. Define who can export named reports, how long data is retained, and how deletion requests are handled.
4. Use fictional records for demonstrations and coursework screenshots.
5. Add the institution's approved privacy and safeguarding contact and incident process before deployment.
