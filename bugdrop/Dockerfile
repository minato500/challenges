FROM php:8.2-apache

RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    curl \
    && curl -fsSL https://deb.nodesource.com/setup_18.x | bash - \
    && apt-get install -y nodejs \
    && mkdir -p /etc/apt/keyrings \
    && wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | gpg --dearmor -o /etc/apt/keyrings/google-chrome.gpg \
    && sh -c 'echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/google-chrome.gpg] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google.list' \
    && apt-get update \
    && apt-get install -y google-chrome-stable fonts-ipafont-gothic fonts-wqy-zenhei fonts-thai-tlwg fonts-freefont-ttf libxss1 --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

# Force PHP configuration to generate warnings before script output
COPY php.ini /usr/local/etc/php/php.ini

# Setup Bot
WORKDIR /bot
COPY bot/package*.json ./
RUN npm install
COPY bot/bot.js ./

# Setup Web
COPY web/src/ /var/www/html/
RUN chown -R www-data:www-data /var/www/html/

# Startup Script
COPY start.sh /start.sh
RUN chmod +x /start.sh

# Expose web service (bot is bound to localhost internally)
EXPOSE 80

CMD ["/start.sh"]
