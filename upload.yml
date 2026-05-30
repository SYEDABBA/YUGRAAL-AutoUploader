name: Auto YouTube Uploader

on:
  schedule:
    - cron: '30 8 * * *' # UTC time (Indian Time ke hisab se roz dopahar 2:00 PM)
  workflow_dispatch: # Isse tum manually bhi jab chaho ek click me upload kar sakte ho

jobs:
  upload:
    runs-on: ubuntu-latest
    steps:
    - name: Checkout Code
      uses: actions/checkout@v3

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-level: '3.10'

    - name: Install Dependencies
      run: |
        pip install groq google-api-python-client google-auth

    - name: Run Auto Uploader
      env:
        GROQ_API_KEY: ${{ secrets.GROQ_API_KEY }}
        YT_REFRESH_TOKEN: ${{ secrets.YT_REFRESH_TOKEN }}
        YT_CLIENT_ID: ${{ secrets.YT_CLIENT_ID }}
        YT_CLIENT_SECRET: ${{ secrets.YT_CLIENT_SECRET }}
        GD_REFRESH_TOKEN: ${{ secrets.GD_REFRESH_TOKEN }}
      run: python uploader.py
