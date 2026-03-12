import socket
import pickle
import io

HOST = "127.0.0.1"  
PORT = 3333  
BUFFER_SIZE = 8

class Response:
  def __init__(self, payload):
    self.payload = payload

class Request:
  def __init__(self, command, key, resource = None):
    self.command = command
    self.key = key
    self.resource = resource

def get_command(command):
    c = command.strip()
    if not c:
        return None
        
    items = c.split()
    
    cmd = items[0].lower()
    key = items[1] if len(items) > 1 else None
    resource = ' '.join(items[2:]) if len(items) > 2 else None
    
    request = Request(cmd, key, resource)
    stream = io.BytesIO()
    pickle.dump(request, stream)
    serialized_payload = stream.getvalue()
    payload_length = len(serialized_payload) + 1
    return payload_length.to_bytes(1, byteorder='big') + serialized_payload

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect((HOST, PORT))
    command = ''

    while command.strip() != 'exit':
        command = input('connected>')
        req = get_command(command)

        if not req:
            continue

        s.send(req)
        data = s.recv(BUFFER_SIZE)

        if not data:
            break

        full_data = data
        message_length = data[0]
        remaining = message_length - len(data)

        while remaining > 0:
            data = s.recv(BUFFER_SIZE)
            full_data = full_data + data
            remaining = remaining - len(data)
            
        stream = io.BytesIO(full_data[1:])  
        try:
            response = pickle.load(stream)
            print(response.payload)
        except EOFError:
            print("Server response: quit")
            break