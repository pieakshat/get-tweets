import os
import csv
import json
import asyncio
import random
import argparse
from dotenv import load_dotenv
from twikit import Client

load_dotenv()
client = Client('en-US')

async def login():
    username_cred = os.getenv('TWITTER_USERNAME')
    email = os.getenv('TWITTER_EMAIL')
    password = os.getenv('TWITTER_PASSWORD')
    if not all([username_cred, email, password]):
        raise Exception("Missing Twitter credentials in environment variables.")
    if os.path.exists('cookies.json'):
        client.load_cookies('cookies.json') 
        print("Using existing cookies")
    else:
        print("Logging in for the first time...")
        await client.login(
            auth_info_1=username_cred,
            auth_info_2=email,
            password=password,
            cookies_file='cookies.json'
        )
        print("Logged in and saved cookies")

async def get_user_tweets_async(username, limit=10):
    try:
        user = await client.get_user_by_screen_name(username)
        user_id = user.id
        tweets = await client.get_user_tweets(user_id, 'Tweets')
        tweet_texts = [tweet.text for tweet in tweets[:limit]]
        return {'success': True, 'tweets': tweet_texts}
    except Exception as e:
        return {'success': False, 'error': str(e)}

async def process_csv(input_csv, output_csv, limit=10, start_from=None):
    file_exists = os.path.isfile(output_csv)
    with open(input_csv, newline='', encoding="utf-8") as infile, \
         open(output_csv, "a", newline='', encoding="utf-8") as outfile:
        reader = csv.DictReader(infile)
        fieldnames = reader.fieldnames + ["tweets"]
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        skip = True if start_from else False
        for row in reader:
            username = row["username"]
            if skip:
                if username == start_from:
                    print(f"➡️ Found {start_from}, resuming from next user...")
                    skip = False
                continue
            print(f"\n🔍 Fetching tweets for {username}...")
            result = await get_user_tweets_async(username, limit=limit)
            if result["success"]:
                row["tweets"] = json.dumps(result["tweets"], ensure_ascii=False)
                print(f"Got {len(result['tweets'])} tweets for {username}")
            else:
                if "Rate limit exceeded" in result["error"]:
                    print("⏳ Rate limit hit, waiting 6 minutes...")
                    await asyncio.sleep(360)
                    result = await get_user_tweets_async(username, limit=limit)
                    if result["success"]:
                        row["tweets"] = json.dumps(result["tweets"], ensure_ascii=False)
                        print(f"Got {len(result['tweets'])} tweets for {username}")
                    else:
                        row["tweets"] = json.dumps([f"Error: {result['error']}"])
                        print(f"Error for {username}: {result['error']}")
                else:
                    row["tweets"] = json.dumps([f"Error: {result['error']}"])
                    print(f"Error for {username}: {result['error']}")
            writer.writerow(row)
            outfile.flush()
            delay = random.uniform(2, 5)
            print(f"⏳ Sleeping {delay:.2f}s before next user...")
            await asyncio.sleep(delay)
    print(f"\nFinished! Results saved dynamically to {output_csv}")

async def main(args):
    await login()
    await process_csv(args.input, args.output, limit=args.limit, start_from=args.startFrom)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fetch latest tweets for users from a CSV file")
    parser.add_argument("--input", required=True, help="Path to input CSV")
    parser.add_argument("--output", required=True, help="Path to output CSV")
    parser.add_argument("--limit", type=int, default=10, help="Number of latest tweets per user (default=10)")
    parser.add_argument("--startFrom", help="Resume after this username (optional)")
    args = parser.parse_args()
    asyncio.run(main(args))  
