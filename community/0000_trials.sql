CREATE TABLE `trials` (
  `correct` integer PRIMARY KEY NOT NULL,
  `sessions` integer NOT NULL DEFAULT 0,
  CHECK (`correct` BETWEEN 0 AND 5)
);
