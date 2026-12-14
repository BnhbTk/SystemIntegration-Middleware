import threading
import time

import pika

consumer_app = "Order Audit App"
queue_name = "audit_queue"
binding_key = "order.#"

with pika.Connection(pika.ConnectionParameters("localhost")) as connection:
    channel = connection.channel()

    channel.exchange_declare(exchange="events_topic", exchange_type="topic", durable=True)
    channel.queue_declare(queue=queue_name, durable=True)
    channel.queue_bind(exchange="events_topic", queue=queue_name, routing_key=binding_key)

    def callback(ch, method, properties, body):
        action=method.routing_key.split(".")[2] # extract the name of the operation
        print(f"Logging an order operation on product {body.decode()} (Operation {action})")
        ch.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_consume(queue=queue_name, on_message_callback=callback)
    print(f"Application {consumer_app} [using {queue_name}] Waiting (binding: {binding_key})...")
  
    stop_event = threading.Event()
    try:
        stop_event.wait()
    except KeyboardInterrupt:
        connection.close()
