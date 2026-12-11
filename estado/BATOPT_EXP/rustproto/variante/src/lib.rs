// comentario nuevo

pub mod parser;
pub mod eval;
pub use parser::tokenize;

pub struct Engine { pub name: String }

impl Engine {
    pub fn new(name: &str) -> Self { Engine { name: name.to_string() } }
    pub fn sprint(&self) -> i32 { 42 }
}

// otro
