from uuid import UUID


def get_client_by_email(cur, email: str):
    cur.execute(
        """
        SELECT client_uuid, email
        FROM client
        WHERE email = %s
        """,
        (email,)
    )
    row = cur.fetchone()
    if not row:
        return None
    return {
        "client_uuid": row[0],
        "email": row[1],
    }


def insert_client(
    cur,
    name: str,
    email: str | None,
    address: str | None,
    created_at,
    updated_at,
) -> UUID:
    cur.execute(
        """
        INSERT INTO client (
            name,
            email,
            address,
            created_at,
            updated_at
        )
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (email) DO NOTHING
        RETURNING client_uuid
        """,
        (name, email, address, created_at, updated_at)
    )

    result = cur.fetchone()
    if result:
        return result[0]

    # conflict happened, fetch existing
    cur.execute(
        "SELECT client_uuid FROM client WHERE email = %s",
        (email,)
    )
    return cur.fetchone()[0]