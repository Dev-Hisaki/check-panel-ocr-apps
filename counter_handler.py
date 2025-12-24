import json
import os

class CounterHandler:
    def __init__(self):
        self.counter = 0
        self.ok = 0
        self.ng = 0

    def increment(self, counter=0, ok=0, ng=0):
        """
        Increase the number of counter by n\n
        Params: counter=0, ok=0, ng=0
        """
        self.counter = self.counter + counter
        self.ok = self.ok + ok
        self.ng = self.ng + ng

        values = {
            'counter' : self.counter,
            'ok' : self.ok,
            'ng' : self.ng
        }

        with open('shared.json', 'w') as f:
            json.dump(values, f)

        # print(f'Counter: {self.counter}, OK: {self.ok}, NG: {self.ng}')
    
    def get_value(self, whatToGet):
        """
        Return the value of counter\n
        params: counter, ok, ng
        """
        if not os.path.exists('shared.json'):
            print("[Reader] File belum ada. Menunggu writer...")
            return 0

        with open('shared.json') as f:
            data = json.load(f)

        print("Returned values: {}".format(data[whatToGet.lower()]))
        return data[whatToGet.lower()]