import threading
import time

import pika

consumer_app = "Payement App"
queue_name = "billing_queue"
binding_key = "payment.#"

with pika.Connection(pika.ConnectionParameters("localhost")) as connection:
    channel = connection.channel()

    channel.exchange_declare(exchange="events_topic", exchange_type="topic", durable=True)
    channel.queue_declare(queue=queue_name, durable=True)
    channel.queue_bind(exchange="events_topic", queue=queue_name, routing_key=binding_key)

    def callback(ch, method, properties, body):
        print(f"Payement order {body.decode()}")
        ch.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_consume(queue=queue_name, on_message_callback=callback)
    print(f"Application {consumer_app} [using {queue_name}] Waiting (binding: {binding_key})...")
  
    stop_event = threading.Event()
    try:
        stop_event.wait()
    except KeyboardInterrupt:
        connection.close()
