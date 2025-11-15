# Truck.Status

🚛 **Truck Repair Status Dashboard** - Interactive web dashboard for tracking truck repair orders from Fleetrock API (Love's Travel Stops)

## Features

- 🔐 Secure JWT/Basic authentication with Fleetrock API
- 📊 Real-time repair order status tracking
- 🎯 Filter by status: notstarted, waiting, inprogress, finished, invoiced, paid, deleted
- 📈 View all statuses at once with combined data
- 💾 Session state management for persistent data
- 🎨 Clean, intuitive UI with status-based color coding
- 📱 Responsive layout with expandable repair order cards
- 🔄 Easy refresh functionality

## Prerequisites

Before you begin, ensure you have:

1. **Python 3.8 or higher** installed
2. **Fleetrock API credentials** (Username and API Key)
3. **JWT enabled** in your Fleetrock account settings:
   - Log into your Fleetrock account
   - Go to Account Settings
   - Enable "Use JSON Web Tokens (JWT)" option

## Installation

1. **Clone the repository:**
   ```bash
   git clone <github.com:SilentDev3/Truck.Status.git>
   cd Truck.Status
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Start the dashboard:**
   ```bash
   streamlit run app.py
   ```

2. **Access the dashboard:**
   - The app will automatically open in your browser
   - Default URL: `http://localhost:8501`

3. **Login and fetch data:**
   - Enter your Fleetrock **Username** in the sidebar
   - Enter your **API Key** (kept secure, not stored)
   - Select a status filter or choose "All"
   - Click **Fetch Data** to retrieve repair orders
   - Use **Refresh** to update the data

## API Endpoints Used

- **Token Endpoint:** `https://loves.fleetrock.com/API/GetToken`
  - Fetches JWT or Basic auth token
  - Parameters: `username`, `key`

- **Repair Orders Endpoint:** `https://loves.fleetrock.com/API/GetRO`
  - Retrieves repair orders by status
  - Parameters: `username`, `status`
  - Authentication: JWT Bearer token or Basic auth

## Status Types

| Status | Description | Icon |
|--------|-------------|------|
| notstarted | Orders not yet started | 🔵 |
| waiting | Waiting for parts/approval | 🟡 |
| inprogress | Currently being worked on | 🟠 |
| finished | Completed repairs | 🟢 |
| invoiced | Orders that have been invoiced | 🟣 |
| paid | Paid orders | ✅ |
| deleted | Deleted/cancelled orders | 🔴 |

## Security Notes

- Credentials are NOT stored persistently
- API keys are entered as password fields (masked input)
- Session state is used only for temporary data storage
- All API calls use HTTPS encryption

## Troubleshooting

**Error: "Failed to get API token"**
- Verify your username and API key are correct
- Ensure you have internet connectivity
- Check that JWT is enabled in your Fleetrock account

**Error: "No repair orders found"**
- The selected status may have no active orders
- Try selecting "All" to see orders from all statuses
- Verify your account has access to repair order data

**Connection timeout**
- Check your internet connection
- Fleetrock API may be temporarily unavailable
- Try again in a few moments

## Dependencies

- **streamlit** - Web app framework
- **requests** - HTTP library for API calls
- **pandas** - Data manipulation and display

## Project Structure

```
Truck.Status/
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## License

This project is provided as-is for use with Fleetrock API integration.

## Support

For Fleetrock API issues, contact Love's Travel Stops support.
For dashboard issues, please open an issue in this repository.
