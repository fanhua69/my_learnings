

from kafka import KafkaProducer

import time

producer = KafkaProducer(bootstrap_servers='localhost:9092')
msg = f"User logged in at {time.time()}"
producer.send('user-logs',msg.encode('utf-16'))
print("Message sent:", msg)


msg2 = f"User 2 logged in at {time.time()}"
producer.send('user-logs',msg2.encode('utf-32'))
print("Message sent:", msg2)

msg3 = f"User 3 logged in at {time.time()}"
producer.send('user-logs',msg3.encode('utf-16'))
print("Message sent:", msg3)


producer.flush()
producer.close()

