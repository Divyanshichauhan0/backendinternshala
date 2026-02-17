CREATE TABLE IF NOT EXISTS users (
    id int primary key auto_increment,
    email varchar(255) not null unique,
    hashed_password varchar(255) not null,
    role enum('admin','user') default 'user',
    created_at timestamp default current_timestamp
);

CREATE TABLE IF NOT EXISTS tasks (
    id int primary key auto_increment,
    title varchar(255) not null,
    description text,
    user_id int not null,
    created_at timestamp default current_timestamp,
    foreign key (user_id) references users(id) on delete cascade
);
