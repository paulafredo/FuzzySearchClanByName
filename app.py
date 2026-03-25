import sys
import requests
import proto.FuzzySearchClanNameReq_pb2 as FuzzySearchClanNameReq_pb2
import proto.FuzzySearchClanByNameResp_pb2 as FuzzySearchClanByNameResp_pb2
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from pprint import pprint

# Configuration
AES_KEY = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
AES_IV = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])

DEFAULT_TOKEN ="eyJhbGciOiJIUzI1NiIsInN2ciI6IjEiLCJ0eXAiOiJKV1QifQ.eyJhY2NvdW50X2lkIjoxNTE2MjQ2MTU5Miwibmlja25hbWUiOiJOTzMwNGIxZDBhMzYiLCJub3RpX3JlZ2lvbiI6Ik1FIiwibG9ja19yZWdpb24iOiJNRSIsImV4dGVybmFsX2lkIjoiMzA0YjFkMGEzNjY2MjAxOTQ5YmFjYjg1Nzc2NDUwZTkiLCJleHRlcm5hbF90eXBlIjo0LCJwbGF0X2lkIjoxLCJjbGllbnRfdmVyc2lvbiI6IjEuMTIwLjI2IiwiZW11bGF0b3Jfc2NvcmUiOjEwMCwiaXNfZW11bGF0b3IiOnRydWUsImNvdW50cnlfY29kZSI6IlJFIiwiZXh0ZXJuYWxfdWlkIjo0NjYwOTE5NDEwLCJyZWdfYXZhdGFyIjoxMDIwMDAwMDcsInNvdXJjZSI6MCwibG9ja19yZWdpb25fdGltZSI6MTc3NDI1NjA3NywiY2xpZW50X3R5cGUiOjIsInNpZ25hdHVyZV9tZDUiOiI3NDI4YjI1M2RlZmMxNjQwMThjNjA0YTFlYmJmZWJkZiIsInVzaW5nX3ZlcnNpb24iOjEsInJlbGVhc2VfY2hhbm5lbCI6ImFuZHJvaWQiLCJyZWxlYXNlX3ZlcnNpb24iOiJPQjUyIiwiZXhwIjoxNzc0NDU4Mjc4fQ.lGP74SeFtxG7fxlhvui3zjBKUFVWP0O3jX6qv0yQpcs"

def encrypt_message(data_bytes):
    """AES-CBC Encryption with PKCS7 Padding"""
    cipher = AES.new(AES_KEY, AES.MODE_CBC, AES_IV)
    return cipher.encrypt(pad(data_bytes, AES.block_size))

def search(clan_name="gasy", token=DEFAULT_TOKEN):
    url = "https://clientbp.ggpolarbear.com/FuzzySearchClanByName"
    
    # 1. Prepare Protobuf Request
    try:
        msg = FuzzySearchClanNameReq_pb2.FuzzySearchClanByNameRequest()
        msg.name = clan_name
        payload = encrypt_message(msg.SerializeToString())
    except Exception as e:
        return print(f"Proto Error: {e}")

    # 2. Setup Headers
    headers = {
        "X-Unity-Version": "2018.4.11f1",
        "ReleaseVersion": "OB52",
        "Content-Type": "application/x-www-form-urlencoded",
        "X-GA": "v1 1",
        "Authorization": f"Bearer {DEFAULT_TOKEN}",
        "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 7.1.2; SM-G998B Build/SP1A.210812.016)",
        "Host": "clientbp.ggpolarbear.com",
        "Connection": "Keep-Alive",
        "Accept-Encoding": "gzip"
    }
    # 3. Execute Request
    try:
        print(f"[*] Searching for: {clan_name}...")
        res = requests.post(url, headers=headers, data=payload)
        
        if res.status_code != 200:
            return print(f"[!] Server Error: {res.status_code}")

        # 4. Decode Response (Directly as Protobuf is unencrypted in response)
        clan_resp = FuzzySearchClanByNameResp_pb2.ClanSearchResponse()
        clan_resp.ParseFromString(res.content)
        
        print(f"[+] Found {len(clan_resp.results)} clans:\n" + "="*40)
        i = 0 
        for clan in clan_resp.results:
            i+=1
            print(f"Clan number {i}")
            print(f"ID: {clan.clan_id}")
            print(f"Nom: {clan.name} (slogan :{clan.slogan })")
            print(f"Level: {clan.level} ")                        
            print(f"Chef : {clan.chef_id}")
            print(f"Membres: {clan.members}/{clan.capacity}")
            print(f"Région: {clan.region}")
            print(f"Gloire: {clan.gloire}")
            print(f"Tags: {clan.tags_json}")
            print("-" * 20)

    except Exception as e:
        print(f"[!] Decode Error: {e}\nRaw Hex: {res.content.hex()[:100]}...")

if __name__ == "__main__":

    while(True):
        if len(sys.argv) > 1:
            target_name = sys.argv[1]
            target_token = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_TOKEN
        else:
            # Prompt user in console
            print("--- Clan Search Tool ---")
            target_name = input("Enter Clan Name (default 'gasy'): ").strip() or "gasy"
            
            choice = input("Use default token? (y/n): ").lower()
            if choice == 'n':
                target_token = input("Enter Token: ").strip()
            else:
                target_token = DEFAULT_TOKEN

        search(target_name, target_token)