# Slack API project
# group members: Hadiqa JAVAID, Nayé KANOUTE, Nicholas DOLLET, Yu Tung CHENG

# Setting up a virtual python environment
# Go to VS code terminal (if using VS code) then type "python -m venv 'name of environment'"
# a virtual python environment is created

# Before running the code make sure to install slack CLI on your computer using powershell

# installing the following labraries using terminal within your venv (if doesn't existe before)
# pip install os
# pip install slack_sdk
# pip install wikipedia
# pip install slack_bolt

# importing the installed libraries
import os
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
# Only for Part 3
import wikipedia
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler


# For setting up the app and the bot using webclient
# Tokens are read from environment variables. Never write them in the code.
# Set them in your terminal before running the script:
#   export SLACK_BOT_TOKEN="xoxb-..."   (Windows PowerShell: $env:SLACK_BOT_TOKEN="xoxb-...")
#   export SLACK_APP_TOKEN="xapp-..."
slack_bot_token = os.environ["SLACK_BOT_TOKEN"]
slack_app_token = os.environ["SLACK_APP_TOKEN"]
client = WebClient(token=slack_bot_token)
app = App(token=slack_bot_token) # only for part3
channel_id="C0A7YLMA5FA"


# Part 1 - Sending a message in a channel
try:
   response = client.chat_postMessage(
       channel="C0A7YLMA5FA",
       text="Hello world, this is group 3"
   )
except SlackApiError as e:
   # You will get a SlackApiError if "ok" is False
   assert e.response["error"] # str like 'invalid_auth', 'channel_not_found'


# Part 2 - Uploading files to a certain channel

# Make sure to edit this path where you store your images folder for the project
IMAGE_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")

# Defining function to post all the images
def part_2_upload_images():

   # Check if folder exists in directory
   if not os.path.exists(IMAGE_FOLDER):
       print(f"Error: Folder '{IMAGE_FOLDER}' not found.")
       return

   # Getting a list of files within the folder
   all_files = os.listdir(IMAGE_FOLDER)
  
   # Filter for images (we don't know how many images we have)
   images = [f for f in all_files if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
  
   if not images:
       print("No images found!")
       return

   # Loop for uploading
   for img in images:
       file_path = os.path.join(IMAGE_FOLDER, img)

       try:
           client.files_upload_v2(
               channel=channel_id,
               file=file_path,
               title=img,
               initial_comment=f"Here is {img}"
           )

       except SlackApiError as e:
           print(f"Failed to upload {img}: {e}")


# Part 3
# Wait for a “Wikipedia:[title]” message in the main channel
# responds with the first paragraph of the corresponding Wikipedia page

@app.message("Wikipedia:")
def search_wikipedia(message, say):
   #Get the user typed words and only extract the term after "Wikipedia:"
   user = message.get("text", "")
   search_term = user.split("Wikipedia:")[1].strip()

   try:
       summary = wikipedia.summary(search_term, sentences=5)
       say(f"{search_term}: \n{summary}")
  
   #Handle with errors
   except wikipedia.exceptions.DisambiguationError:
       say(f"{search_term}' has too many meanings.")
   except wikipedia.exceptions.PageError:
       say(f"Couldn't find a page for '{search_term}'.")
   except Exception as e:
       say(f"Error: {e}")


# Call the function
if __name__ == "__main__":
  
   # Run the function for part 2:
   part_2_upload_images()
   print("Bot is running! Go to Slack and Type 'Wikipedia: [any words]'")

   # Run the function for part 3:
   SocketModeHandler(app, slack_app_token).start()