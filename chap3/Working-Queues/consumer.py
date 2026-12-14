import threading
import time
import pika

# ch: channel, method: information about routing, properties: meta-data about the message, body: the payload
def callback(ch, method, properties, body):
    msg=body.decode()
    print(f" Received from {method.exchange}: {msg}")
    time.sleep(15) # simulate a heavy task
    # send a manual acknowledgement to the middleware
    ch.basic_ack(delivery_tag=method.delivery_tag)
    
connection = pika.Connection(pika.ConnectionParameters('localhost'))
channel = connection.channel()
channel.queue_declare(queue='hello', durable=True, arguments={'x-queue-type': 'quorum'})
channel.basic_qos(prefetch_count=1) # limits unacknowledged messages to 1
channel.basic_consume(queue='hello',
                        #auto_ack=True, # When activated, sending the message to the consumer is an aknownledgement
                        on_message_callback=callback)

print(' Waiting for messages. To exit press CTRL+C')

stop_event = threading.Event()
# Wait for the event loop, other wise the program, otherwise the program will just exit
try:
    stop_event.wait()
except KeyboardInterrupt:
    connection.close()
