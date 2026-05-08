const express = require('express');
const puppeteer = require('puppeteer');

const app = express();
app.use(express.urlencoded({ extended: true }));

const FLAG =  "defcon{c5p_byp4ss_us1ng_php_w4rn1ng5_h3h3}";

async function visit(url) {
    let browser;
    try {
        browser = await puppeteer.launch({
            args: ['--no-sandbox', '--disable-setuid-sandbox']
        });
        const page = await browser.newPage();
        
        await page.setCookie({
            name: 'flag',
            value: FLAG,
            domain: 'localhost',
            httpOnly: false 
        });

        await page.goto(url, { waitUntil: 'networkidle2', timeout: 5000 });
        await new Promise(resolve => setTimeout(resolve, 3000));
        
    } catch (e) {
        console.error("Error visiting URL:", e.message);
    } finally {
        if (browser) {
            await browser.close();
        }
    }
}

app.post('/visit', async (req, res) => {
    const url = req.body.url;
    if (url && (url.startsWith('http://localhost/') || url.startsWith('http://127.0.0.1/'))) {
        visit(url); 
        res.send("Admin will review your request shortly.");
    } else {
        res.status(403).send("Admin only visits localhost");
    }
});

app.listen(3000, () => {
    console.log('Bot cluster started on port 3000');
});
