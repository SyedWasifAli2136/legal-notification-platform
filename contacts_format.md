# contacts.xlsx — Expected Format

The system reads from a `contacts.xlsx` file in the project root. The file must contain the following columns:

| Column | Type | Description |
|---|---|---|
| `POI_Name` | string | Full name of the person to notify |
| `Phone_Number` | string | Phone number in E.164 format e.g. `+1XXXXXXXXXX` |
| `Case_Number` | string | Legal case reference number |
| `Firm_Name` | string | Name of the law firm initiating the notification |
| `Callback_Number` | string | Number the recipient can call back |
| `Caller_Name` | string | Name of the agent/representative making the call |
| `Status` | string | Call status — set to `Not Called` or `Pending` for new contacts |
| `Actual_Recipient` | string | Auto-filled by system — who actually answered the call |

## Status Values

| Status | Meaning |
|---|---|
| `Not Called` | Contact has not been attempted yet |
| `Pending` | Scheduled but not yet called |
| `Delivered to Debtor` | POI confirmed and notification delivered |
| `Delivered to Non-Debtor` | Someone else answered, notification delivered |
| `Completed Successfully` | Call completed |
| `Call Failed` | Call could not be connected |

## Example Row

| POI_Name | Phone_Number | Case_Number | Firm_Name | Callback_Number | Caller_Name | Status | Actual_Recipient |
|---|---|---|---|---|---|---|---|
| John Doe | +12345678901 | CASE-2024-001 | ABC Law Firm | +19876543210 | Sarah Mitchell | Not Called | |
