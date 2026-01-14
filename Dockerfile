# This Dockerfile creates an environment with Python, Google Chrome,
# the correct chromedriver, and cron to run a scheduled task.

# Start with a slim Python base image
FROM python:3.9-slim

# Install system dependencies, including cron and tools to install Chrome
RUN apt-get update && apt-get install -y \
    tzdata\
    cron \
    wget \
    unzip \
    --no-install-recommends

# Set the timezone using a symbolic link and reconfigure tzdata
RUN ln -fs /usr/share/zoneinfo/Asia/Kolkata /etc/localtime && \
    dpkg-reconfigure -f noninteractive tzdata

# Install Google Chrome
RUN wget -q https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
RUN apt-get install -y ./google-chrome-stable_current_amd64.deb --fix-broken --no-install-recommends
RUN rm google-chrome-stable_current_amd64.deb

# Install ChromeDriver
# Note: You may need to update this URL if a new version of Chrome is released.
# Find the correct version here: https://googlechromelabs.github.io/chrome-for-testing/
RUN wget -q https://storage.googleapis.com/chrome-for-testing-public/140.0.7339.82/linux64/chromedriver-linux64.zip && \
    unzip chromedriver-linux64.zip && \
    mv -f chromedriver-linux64/chromedriver /usr/local/bin/chromedriver && \
    rm chromedriver-linux64.zip

# Install Python dependencies
RUN pip install selenium

# Create a directory for our application
WORKDIR /app

# Copy the Python script into the container
COPY oneplus_script.py .

# Copy the cron file into the cron directory
COPY my-cron /etc/cron.d/my-cron

# Give execution rights on the cron job
RUN chmod 644 /etc/cron.d/my-cron

# Apply the cron job
RUN crontab /etc/cron.d/my-cron

# Create a log file to be able to see cron's output
RUN touch /var/log/cron.log

# Start the cron daemon in the foreground
# The -f flag is important to keep the container running.
CMD ["cron", "-f"]