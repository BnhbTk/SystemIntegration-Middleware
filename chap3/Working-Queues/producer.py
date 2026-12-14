import json
import sys

import pika

# Create a connection
connection = pika.Connection(pika.ConnectionParameters('localhost'))

# Open a channel
channel = connection.channel()

# Declare or use the queue hello
channel.queue_declare(queue='hello', durable=True, arguments={'x-queue-type': 'quorum'})

# Data to be sent
msg=sys.argv[1]


channel.basic_publish(exchange='',           # the default exchange
                        routing_key="hello", # the queue name
                        body=msg)            # the payload
print("The message has been sent")

# Close the connection
connection.close()
