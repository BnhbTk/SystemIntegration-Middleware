import sys

import pika

# With a context manager, there is no need to close the connection, it will be made once the context manager terminates
with pika.Connection(pika.ConnectionParameters("localhost")) as connection:
    event= sys.argv[1] or ""
    payload = sys.argv[2] or ""
    if not event or not payload:
        print("Usage: Agent.py <event> <object>")
        sys.exit(-1)
    
    channel = connection.channel()
    channel.exchange_declare(exchange="events_topic", exchange_type="topic", durable=True)

    channel.basic_publish(
        exchange="events_topic",
        routing_key=event,
        body=payload,
        properties=pika.BasicProperties(delivery_mode=2), #2 to make the event persistent on the disk
        # Disk persistence is not mandatory unless we consider the message is so important
    )

    print(f"Published '{event}' to 'events_topic'")
