#!/bin/bash

cd /bot && node bot.js &
apache2-foreground
