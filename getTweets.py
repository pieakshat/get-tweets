from twikit import Client
import os
import asyncio
from dotenv import load_dotenv


async def get_user_tweets_async(username):
    """Async function to get user tweets using twikit"""
    load_dotenv()  # Load environment variables from .env file
    try:
        # Get credentials from environment variables
        username_cred = os.getenv('TWITTER_USERNAME')
        email = os.getenv('TWITTER_EMAIL')
        password = os.getenv('TWITTER_PASSWORD')
        
        if not all([username_cred, email, password]):
            return {
                'success': False,
                'error': 'Missing Twitter credentials in environment variables. '
                         'Please set TWITTER_USERNAME, TWITTER_EMAIL, and TWITTER_PASSWORD.'
            }
        
        # Initialize client and login
        client = Client('en-US')
        await client.login(
            auth_info_1=username_cred,
            auth_info_2=email,
            password=password,
            cookies_file='cookies.json'
        )
        
        # Get user by screen name
        user = await client.get_user_by_screen_name(username)
        user_id = user.id
        
        # Fetch tweets
        tweets = await client.get_user_tweets(user_id, 'Tweets')
        
        # Serialize tweets
        tweet_list = []
        for tweet in tweets:
            tweet_list.append({
                'id': str(tweet.id),
                'text': tweet.text,
                'created_at': str(getattr(tweet, 'created_at', None)),
                'user_id': str(getattr(tweet, 'user_id', None)),
            })
        
        return {'success': True, 'tweets': tweet_list, 'user_id': str(user_id)}
    
    except Exception as e:
        return {'success': False, 'error': str(e)}


if __name__ == "__main__":
    # Run the async function properly
    result = asyncio.run(get_user_tweets_async("pieakshat"))
    print(result)
