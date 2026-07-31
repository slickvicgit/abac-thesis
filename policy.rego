package authz

default allow = false

allow if {
    input.subject == "manager"
    input.action == "read"
    input.resource == "doc123"
}
