
from kafka import KafkaConsumer

consumer = KafkaConsumer (
    'user-logs',
    bootstrap_servers='localhost:9092',
    auto_offset_reset='earliest',
    #auto_offset_reset='latest',

    group_id='test-group-3',
    consumer_timeout_ms=5000
)

print(type(consumer))

enc = ['utf-8']
decodedMsgs = []

for message in consumer:
    decoded = None
    for e in enc:
        try:
            decoded = message.value.decode(e)
            decodedMsgs.append(decoded)
            print("Decoding successfully:" , decoded)
            break
        except UnicodeDecodeError:
            print("Decoding error")
        else:
            print("Not known exception")
        finally:
            print("exception processed")
    if decoded is None:
        print("Error: cannode decode", message.value)



print("Have processed messages")

consumer.close()