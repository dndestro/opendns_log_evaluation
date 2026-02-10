🛡️ Children Surveillance (OpenDNS Tracker)
If you need to track your children's internet activity, this script provides automated support by analyzing OpenDNS logs.

📋 Prerequisites
Before running the script, follow these steps to set up your environment:

Create an account: Sign up at OpenDNS.

Network Setup: Configure your home network to use OpenDNS as your DNS server.

Enable Stats: Log in to the OpenDNS Dashboard, go to Settings, and click the Stats icon to enable logging.

Find your Network ID: * Check your browser's URL while in the settings page.

Example: https://dashboard.opendns.com/settings/012345678/stats

Your Network ID is 012345678.

🚀 How to Use
Configuration: Open the script and fill in your credentials:

USER_NAME

PASSWORD

NETWORK_ID

Execution: Run the script to check if any sensitive topics or categories have been accessed.

📊 Features
Once executed, the script will:

Summarize Data: Print a table showing the number of accesses per category.

Visualize Trends: Generate a graph based on the access table.

Export Logs: Save the raw OpenDNS log into a .csv file for further analysis.
