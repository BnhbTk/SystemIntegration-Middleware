import sys
import threading
import uuid

import pika


class FactClient:
    def __init__(self):
        self.connection = pika.Connection(pika.ConnectionParameters(host="localhost"))
        self.channel = self.connection.channel()

        # Create an exclusive, auto-generated callback queue for replies
        # This is temporary queue used only to listen to the result
        # RabbitMQ will generate a random name for this queue
        result = self.channel.queue_declare(queue="", exclusive=True)
        self.callback_queue = result.method.queue

        # Tell the middleware that the client is waiting on this queue
        # Auto ACK is turned on since we just get the result
        self.channel.basic_consume(
            queue=self.callback_queue,
            on_message_callback=self.on_response,
            auto_ack=True,
        )

        # we don't have the answer yet
        self.response = None
        
        # This ID is used to be sure that we get the right response
        self.corr_id = None
        
        # Continue to process events while blocking
        self.response_event = threading.Event()

    def on_response(self, ch, method, props, body):
        # Verify the response belongs to this specific request
        if self.corr_id == props.correlation_id:
            self.response = body
            self.response_event.set() # wake up the call

    # We can use magic python to make things more natural
    def __call__(self, n):
        self.response = None
        self.corr_id = str(uuid.uuid4()) # this is a random number used to track the message
        self.response_event.clear()

        self.channel.basic_publish(
            exchange="",
            routing_key="rpc_queue",
            properties=pika.BasicProperties(
                reply_to=self.callback_queue, # Tells the consumer which queue is used
                correlation_id=self.corr_id, # The ID to track the query
            ),
            body=str(n),
        )

        # Block until the event of getting a response comes
        # Note that this can be dangersous since if the answer never comes, the client can be
        # blocked forever. We can solve this problem by setting a timetout
        if not self.response_event.wait():
            raise TimeoutError(f"RPC call for {n} timed out")

        return int(self.response)

if __name__ == "__main__":
    fact = FactClient()
    n=int(sys.argv[1]) or 5
    print(f" >>> Requesting fact({n})")
    response = fact(n) # Note that thank to Python magic methods (here __call__) the call has the same syntax form as a local call
    print(f" >>> The results is {response}")
