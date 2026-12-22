CREATE TABLE tasks (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title varchar(160) NOT NULL CHECK (length(trim(title)) > 0),
    created_at timestamptz NOT NULL DEFAULT now()
);

INSERT INTO tasks (title) VALUES ('Read the course notes');
