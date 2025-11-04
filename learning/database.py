from sqlmodel import Field, Session, SQLModel, create_engine

DATABASE_URL = 'postgresql://postgres:heritage2001@localhost/fastapi'


class posts(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str
    content: str
    published: bool = True


post_1 = posts(title="Deadpond", content="Dive Wilson")
post_2 = posts(title="Spider-Boy", content="Pedro Parqueador")
post_3 = posts(title="Rusty-Man", content="Tommy Sharp")


engine = create_engine(DATABASE_URL)


SQLModel.metadata.create_all(engine)

with Session(engine) as session:
    session.add(post_1)
    session.add(post_2)
    session.add(post_3)
    session.commit()
