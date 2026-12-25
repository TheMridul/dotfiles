"""A cache in front of a database. Shows word-timed cues and the backend pieces."""
from lesson_kit import *
from lesson_kit.backend import *


class CacheHit(Lesson):
    series, name = "Example", "Why add a cache?"

    def construct(self):
        self.opening("Your database is slow. Let's stop asking it the same question twice.")
        client, server = Client().move_to(LEFT * 5), Server("API").move_to(LEFT * 0.6)
        cache = Cache().move_to(RIGHT * 4.4 + UP * 2)
        db = Database().move_to(RIGHT * 4.4 + DOWN * 1.6)
        ask, look, query = connect(client, server), connect(server, cache), connect(server, db)
        with self.say("Here's a client, a server and a database. The client asks for a page, so the server asks the database, and waits.") as line:
            self.play(FadeIn(client, server, db), run_time=0.6)
            self.play(GrowArrow(ask), GrowArrow(query), run_time=0.5)
            line.until("asks for")
            self.play(send(ask))
            line.until("asks the database")
            self.play(send(query), server.status(WARM))
        with self.say("Now put a cache in between. The first request misses, so the answer still comes from the database.") as line:
            line.until("a cache")
            self.play(FadeIn(cache), GrowArrow(look), run_time=0.6)
            line.until("misses")
            self.play(cache.flash(hit=False), run_time=0.6)
            line.until("comes from")
            self.play(send(query, back=True))
        with self.say("The second time, the cache already has it, and the database does nothing.") as line:
            line.until("the cache")
            self.play(send(look), run_time=0.7)
            self.play(cache.flash(), server.status(OK), run_time=0.6)
            line.until("the database")
            self.play(db.animate.set_opacity(0.3), query.animate.set_opacity(0.3), run_time=0.5)
        self.wait(1)
