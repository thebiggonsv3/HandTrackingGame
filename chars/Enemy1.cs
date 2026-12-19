using Godot;

public partial class Enemy1 : CharacterBody2D
{
    [Export]
    public int MaxHP = 100;

    [Export]
    public float Speed = 100f;

    [Export]
    public float PatrolDistance = 150f;

    [Export]
    public int AttackDamage = 20;

    [Export]
    public float AttackCooldown = 1f;

    private int _currentHP;

    private Vector2 _startPosition;
    private int _direction = 1;
    private float _attackCooldown;

    public override void _Ready()
    {
        _currentHP = MaxHP;
        AddToGroup("enemies");

        // Remember where the enemy started
        _startPosition = GlobalPosition;
    }

    public override void _PhysicsProcess(double delta)
    {
        float dt = (float)delta;
        _attackCooldown -= dt;

        // Move horizontally
        Velocity = new Vector2(_direction * Speed, Velocity.Y);

        // Turn around at patrol limits
        if (GlobalPosition.X >= _startPosition.X + PatrolDistance)
            _direction = -1;

        if (GlobalPosition.X <= _startPosition.X - PatrolDistance)
            _direction = 1;

        MoveAndSlide();

        // May consider moving everything below to its own file, shared for all enemies
        if (_attackCooldown <= 0f)
        {
            // GetSlideCollisionCount() returns the number of collisions detected during the last MoveAndSlide() call.
            for (int i = 0; i < GetSlideCollisionCount(); i++)
            {
                // Get the collision object for the current index
                KinematicCollision2D collision = GetSlideCollision(i);

                // Check if the collision is with the player
                if (collision.GetCollider() is Player player)
                {
                    player.Health.TakeDamage(AttackDamage);
                    _attackCooldown = AttackCooldown;
                    break;
                }
            }
        }
    }

    // Damage mechanic
    public void TakeDamage(int damage)
    {
        _currentHP -= damage;

        if (_currentHP <= 0)
        {
            Die();
        }
    }

    // Goes kaboom when death
    private async void Die()
    {
        await ToSignal(GetTree().CreateTimer(1f), "timeout");
        QueueFree();
    }
}